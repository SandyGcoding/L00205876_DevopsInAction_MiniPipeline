#Allow Jenkins to supply the approved Docker image dynamically for each deployment.
variable "Image" {
  description = "Docker Hub image reference for Butters Veg"
  type        = string
}

#Identify the Kubernetes namespace containing resources.
variable "Namespace" {
  description = "Kubernetes namespace for Butters Veg"
  type        = string
  default     = "default"
}