terraform {
  required_version = ">= 1.9"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.28"
    }
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }

  # Local state is used by default so `terraform init && terraform apply` works
  # out of the box for a quickstart. For team use, configure a remote backend:
  #
  # backend "azurerm" {
  #   resource_group_name  = "<pre-existing-state-rg>"
  #   storage_account_name = "<pre-existing-state-storage-account>"
  #   container_name       = "tfstate"
  #   key                  = "helpdesk-copilot.tfstate"
  # }
  #
  # Create the storage account/container once, out of band, then uncomment
  # the block above and re-run `terraform init -migrate-state`.
}

provider "azurerm" {
  features {
    key_vault {
      # Allows `terraform destroy` to fully purge the Key Vault instead of
      # leaving it soft-deleted, so re-applying with the same name works.
      purge_soft_delete_on_destroy    = true
      recover_soft_deleted_key_vaults = true
    }
  }
}

provider "azapi" {}
