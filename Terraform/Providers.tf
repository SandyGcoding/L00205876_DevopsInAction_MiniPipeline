terraform {
  required_version = "~> 1.17.0"

  cloud {
    organization = "ATUL00205876_Limited"

    workspaces {
      name = "ButtersVeg"
    }
  }

  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.38"
    }
  }
}

provider "kubernetes" {
  config_path    = pathexpand("~/.kube/config")
  config_context = "minikube"
}