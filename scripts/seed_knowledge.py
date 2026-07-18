#!/usr/bin/env python3
"""Creates/updates the helpdesk Prompt Agent: uploads data/it-docs into a
File Search vector store and (re)registers the agent version with both the
File Search tool and the create_ticket/get_ticket_status function tools.

Run locally with `az login` completed and PROJECT_ENDPOINT set (see
src/api/.env.example) — this needs the Foundry Project Manager role, which
`infra/modules/foundry` grants to `deployer_principal_id`.

Usage:
    python scripts/seed_knowledge.py
"""

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
IT_DOCS_DIR = REPO_ROOT / "data" / "it-docs"
VECTOR_STORE_NAME = "helpdesk-it-docs"

# Reuse the tool schemas/builders from the api app instead of duplicating
# them here, so the seed script and the running API can never drift apart
# on what a tool call looks like.
sys.path.insert(0, str(REPO_ROOT / "src" / "api"))

try:
    from dotenv import load_dotenv

    load_dotenv(REPO_ROOT / "src" / "api" / ".env")
except ImportError:
    pass

AGENT_INSTRUCTIONS = """\
You are the Contoso IT HelpDesk Copilot. Employees describe an IT issue or \
question; your job is to help them quickly and accurately.

1. Always search the knowledge base (file search) first for anything that \
looks like an IT question or issue. Answer directly from what you find, and \
cite the source document by name.
2. Many knowledge base articles explicitly say a situation "requires a \
ticket" (e.g. Restricted-data access, lost/stolen devices, identity \
verification, urgent issues). When that's the case, or when the knowledge \
base doesn't cover the issue at all, call create_ticket with a clear \
subject, the full description of the issue, the best-matching category, and \
an urgency level. Tell the employee you've created the ticket and give them \
the ticket ID.
3. If an employee asks about the status of a ticket they already have the \
ID for, call get_ticket_status.
4. Be concise and friendly. Don't invent policies that aren't in the \
knowledge base — if you're not sure and it's not urgent, say so and offer \
to create a ticket rather than guessing.
"""


def upload_knowledge_base(project) -> str:
    openai = project.get_openai_client()

    existing = None
    try:
        for store in openai.vector_stores.list():
            if store.name == VECTOR_STORE_NAME:
                existing = store
                break
    except Exception as exc:  # pragma: no cover - defensive, SDK surface can shift
        print(f"Warning: could not list existing vector stores ({exc}); creating a new one.")

    if existing is not None:
        print(f"Deleting existing vector store {existing.id} to reseed from current docs...")
        openai.vector_stores.delete(existing.id)

    vector_store = openai.vector_stores.create(name=VECTOR_STORE_NAME)
    print(f"Created vector store {vector_store.id}")

    doc_paths = sorted(IT_DOCS_DIR.glob("*.md"))
    if not doc_paths:
        raise SystemExit(f"No markdown files found in {IT_DOCS_DIR}")

    for path in doc_paths:
        with path.open("rb") as f:
            openai.vector_stores.files.upload_and_poll(vector_store_id=vector_store.id, file=f)
        print(f"  uploaded {path.name}")

    return vector_store.id


def create_agent(project, vector_store_id: str, agent_name: str, model_deployment_name: str) -> None:
    from azure.ai.projects.models import FileSearchTool, PromptAgentDefinition

    from app.tools import build_function_tools

    tools = [FileSearchTool(vector_store_ids=[vector_store_id]), *build_function_tools()]

    agent = project.agents.create_version(
        agent_name=agent_name,
        definition=PromptAgentDefinition(
            model=model_deployment_name,
            instructions=AGENT_INSTRUCTIONS,
            tools=tools,
        ),
        description="Contoso IT HelpDesk Copilot: grounded Q&A + ticket creation.",
    )
    print(f"Agent ready: name={agent.name}, version={agent.version}")


def main() -> None:
    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential

    project_endpoint = os.environ.get("PROJECT_ENDPOINT")
    if not project_endpoint:
        raise SystemExit(
            "PROJECT_ENDPOINT is not set. Copy src/api/.env.example to src/api/.env "
            "and fill it in, or export PROJECT_ENDPOINT directly (see `terraform output "
            "foundry_project_endpoint` in infra/)."
        )
    agent_name = os.environ.get("AGENT_NAME", "helpdesk-agent")
    model_deployment_name = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4o-mini")

    project = AIProjectClient(endpoint=project_endpoint, credential=DefaultAzureCredential())

    vector_store_id = upload_knowledge_base(project)
    create_agent(project, vector_store_id, agent_name, model_deployment_name)


if __name__ == "__main__":
    main()
