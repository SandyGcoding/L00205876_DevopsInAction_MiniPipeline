# Persistent Stock Storage

resource "kubernetes_persistent_volume_claim_v1" "StockStorage" {
  metadata {
    name      = "butters-veg-storage"
    namespace = var.Namespace
  }

  spec {
    access_modes       = ["ReadWriteOnce"]
    storage_class_name = "standard"

    resources {
      requests = {
        storage = "1Gi"
      }
    }
  }

  #Protect the existing PVC against Terraform-planned destruction while this lifecycle rule remains configured.
  lifecycle {
    prevent_destroy = true
  }
}


# Application Deployment

resource "kubernetes_deployment_v1" "ButtersVeg" {
  metadata {
    name      = "butters-veg"
    namespace = var.Namespace
  }

  spec {
    replicas = 1

    #Preserve single-instance approach to Excel stock management.
    strategy {
      type = "Recreate"
    }

    selector {
      match_labels = {
        app = "butters-veg"
      }
    }

    template {
      metadata {
        labels = {
          app = "butters-veg"
        }
      }

      spec {
        # Disable unnecessary service account tokens and service links
        automount_service_account_token = false
        enable_service_links            = false
        init_container {
          name  = "initialise-stock"
          image = var.Image

          security_context {
            run_as_user = 0
            # Prevent privilege escalation within the initialisation container
             allow_privilege_escalation = false
          }

          command = [
            "/bin/sh",
            "-c",
            <<-EOT
              set -e
              if [ ! -f /data/Veg.xlsx ]; then
                cp /app/Veg.xlsx /data/Veg.xlsx
              fi
              chown appuser:appuser /data /data/Veg.xlsx
            EOT
          ]

          volume_mount {
            name       = "stock-storage"
            mount_path = "/data"
          }
        }

        container {
          name = "butters-veg"
          #Support dynamic image versioning through Jenkins.
          image = var.Image

          command = [
            "/bin/sh",
            "-c",
            <<-EOT
              set -e
              ln -sf /data/Veg.xlsx /app/Veg.xlsx
              exec gunicorn --bind 0.0.0.0:5000 --workers 1 --threads 4 --access-logfile - ButtersVegApp:app
            EOT
          ]

          port {
            container_port = 5000
          }

          env { #Reference to Kubernetest Secret to avoid storing secret in Terraform state
            name = "BUTTERS_VEG_SECRET_KEY"

            value_from {
              secret_key_ref {
                name = "butters-veg-secret"
                key  = "BUTTERS_VEG_SECRET_KEY"
              }
            }
          }

          volume_mount {
            name       = "stock-storage"
            mount_path = "/data"
          }
        }

        volume {
          name = "stock-storage"

          persistent_volume_claim {
            #Create an implicit Terraform dependency between the deployment and persistent storage.
            claim_name = kubernetes_persistent_volume_claim_v1.StockStorage.metadata[0].name
          }
        }
      }
    }
  }
  #Ensure	Terraform waits for the application deployment to complete.
  wait_for_rollout = true
}


# Application Service

resource "kubernetes_service_v1" "ButtersVegService" {
  metadata {
    name      = "butters-veg-service"
    namespace = var.Namespace
  }

  spec {
    type = "ClusterIP"

    selector = {
      app = "butters-veg"
    }

    port {
      port        = 80
      target_port = 5000
    }
  }
}