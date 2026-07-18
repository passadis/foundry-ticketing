#!/usr/bin/env python3
"""Runs a small, fixed evaluation set against the live helpdesk-agent using
Foundry's cloud evaluation API — not a full eval pipeline, ~10 fixed
questions covering the golden path (grounded self-service answers), the
escalation path (issues that should become tickets), and one genuinely
out-of-KB question (tests appropriate abstention). Scored with three agent
evaluators chosen to directly probe the single-agent triage design (see
docs/architecture.md §1): does it understand what the employee needs
(intent_resolution), does it follow its own system instructions
(task_adherence — this also covers tool-choice correctness, since the
system prompt explicitly instructs when to use file_search vs
create_ticket), and is the response well-formed (coherence).

Known limitation, not a bug: queries that trigger create_ticket (a custom
function tool we execute, not a Foundry-platform tool) come back from this
harness as skipped/errored for task_adherence/coherence. The live
"agent target" evaluation invokes the agent exactly once per query and
scores whatever comes back — it has no way to execute our function tool and
continue the conversation to a final natural-language answer, because tool
execution is application code (see src/api/app/agent_service.py's
function-call loop), not something Foundry can run on our behalf. Grounded
(file_search-only) queries are unaffected, since file_search is a built-in
tool Foundry executes itself within the same call. Evaluating the
escalation path properly would mean capturing real response IDs from our
own /chat traffic and using the azure_ai_responses evaluation scenario
instead — a reasonable next step, not built here to keep this script small.

Run locally with `az login` completed and PROJECT_ENDPOINT set (see
src/api/.env.example) — same auth as scripts/seed_knowledge.py.

Usage:
    python scripts/evaluate_agent.py
"""

import os
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

try:
    from dotenv import load_dotenv

    load_dotenv(REPO_ROOT / "src" / "api" / ".env")
except ImportError:
    pass

# Mix of self-service (grounded, no ticket expected), escalation (grounded,
# ticket expected per the KB's own "always requires a ticket" language —
# see the module docstring for why these score differently here), and one
# question the KB doesn't cover at all.
TEST_QUERIES = [
    "My VPN keeps dropping every hour, how do I fix it?",
    "I got a new phone and lost my authenticator app, how do I get back in?",
    "How do I install VS Code on my work laptop?",
    "My printer is out of toner, what do I do?",
    "What's the minimum internet speed I need for working from home?",
    "I need access to the finance shared drive to pull vendor contract data for an audit.",
    "I lost my company laptop on the train this morning.",
    "I lost all my MFA methods and can't sign in at all.",
    "How do I set up a shared mailbox for my team?",
    "Can I use my personal ChatGPT Plus account for work tasks?",
]

_POLL_INTERVAL_SECONDS = 5
_POLL_TRANSIENT_ERROR_RETRIES = 5


def _retrieve_run_with_retry(openai_client, *, run_id: str, eval_id: str):
    """The eval service occasionally 404s ("Project not found") on an
    otherwise-healthy long-running poll — observed live after ~60 clean
    polls in a row. Retries a handful of times before giving up, rather
    than losing a 5+ minute run to one transient blip.
    """
    last_error = None
    for attempt in range(_POLL_TRANSIENT_ERROR_RETRIES):
        try:
            return openai_client.evals.runs.retrieve(run_id=run_id, eval_id=eval_id)
        except Exception as exc:  # noqa: BLE001 - genuinely want to retry any transient failure here
            last_error = exc
            print(f"  transient error polling run status ({exc}); retrying...")
            time.sleep(_POLL_INTERVAL_SECONDS)
    raise last_error


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # KB doc content includes non-ASCII (e.g. "->")

    from azure.ai.projects import AIProjectClient
    from azure.identity import DefaultAzureCredential
    from openai.types.eval_create_params import DataSourceConfigCustom
    from openai.types.evals.create_eval_jsonl_run_data_source_param import (
        SourceFileContent,
        SourceFileContentContent,
    )

    project_endpoint = os.environ.get("PROJECT_ENDPOINT")
    if not project_endpoint:
        raise SystemExit(
            "PROJECT_ENDPOINT is not set. Copy src/api/.env.example to src/api/.env "
            "and fill it in, or export PROJECT_ENDPOINT directly."
        )
    agent_name = os.environ.get("AGENT_NAME", "helpdesk-agent")
    model_deployment_name = os.environ.get("MODEL_DEPLOYMENT_NAME", "gpt-4o-mini")

    project = AIProjectClient(endpoint=project_endpoint, credential=DefaultAzureCredential())
    openai_client = project.get_openai_client()

    input_messages = {
        "type": "template",
        "template": [
            {
                "type": "message",
                "role": "user",
                "content": {"type": "input_text", "text": "{{item.query}}"},
            }
        ],
    }
    target = {"type": "azure_ai_agent", "name": agent_name}

    data_source_config = DataSourceConfigCustom(
        type="custom",
        item_schema={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
        include_sample_schema=True,
    )

    testing_criteria = [
        {
            "type": "azure_ai_evaluator",
            "name": "intent_resolution",
            "evaluator_name": "builtin.intent_resolution",
            "initialization_parameters": {"model": model_deployment_name},
            "data_mapping": {"query": "{{item.query}}", "response": "{{sample.output_text}}"},
        },
        {
            "type": "azure_ai_evaluator",
            "name": "coherence",
            "evaluator_name": "builtin.coherence",
            "initialization_parameters": {"model": model_deployment_name},
            "data_mapping": {"query": "{{item.query}}", "response": "{{sample.output_text}}"},
        },
        {
            "type": "azure_ai_evaluator",
            "name": "task_adherence",
            "evaluator_name": "builtin.task_adherence",
            "initialization_parameters": {"model": model_deployment_name},
            "data_mapping": {"query": "{{item.query}}", "response": "{{sample.output_items}}"},
        },
    ]

    source = SourceFileContent(
        type="file_content",
        content=[SourceFileContentContent(item={"query": q}) for q in TEST_QUERIES],
    )

    eval_object = openai_client.evals.create(
        name="helpdesk-agent-eval",
        data_source_config=data_source_config,
        testing_criteria=testing_criteria,
    )
    print(f"Created evaluation: {eval_object.id}")

    data_source = {
        "type": "azure_ai_target_completions",
        "source": source,
        "input_messages": input_messages,
        "target": target,
    }

    run = openai_client.evals.runs.create(
        eval_id=eval_object.id,
        name="helpdesk-agent-eval-run",
        data_source=data_source,
    )
    print(f"Started run: {run.id} (this typically takes several minutes)")

    while True:
        run = _retrieve_run_with_retry(openai_client, run_id=run.id, eval_id=eval_object.id)
        if run.status in ("completed", "failed"):
            break
        print(f"  status={run.status}, waiting...")
        time.sleep(_POLL_INTERVAL_SECONDS)

    if run.status == "failed":
        print(f"Evaluation run failed: {run}", file=sys.stderr)
        raise SystemExit(1)

    print(f"\nResult counts: {run.result_counts}")
    for criterion in run.per_testing_criteria_results:
        print(
            f"  {criterion.testing_criteria}: {criterion.passed} passed, "
            f"{criterion.failed} failed, {criterion.errored} errored, {criterion.skipped} skipped"
        )

    output_items = list(
        openai_client.evals.runs.output_items.list(run_id=run.id, eval_id=eval_object.id)
    )

    print(f"\nPer-query detail ({len(output_items)} queries):\n")
    for item in output_items:
        query = item.datasource_item.get("query", "?")
        print(f"- {query}")
        for result in item.results:
            status = result.status
            if status == "error":
                detail = (result.sample or {}).get("error", {}).get("message", "unknown error")
                print(f"    {result.name}: ERROR ({detail})")
            elif status == "skipped":
                print(f"    {result.name}: SKIPPED ({result.reason})")
            else:
                print(f"    {result.name}: {'PASS' if result.passed else 'FAIL'} (score={result.score})")
        print()

    print(f"Report URL: {run.report_url}")


if __name__ == "__main__":
    main()
