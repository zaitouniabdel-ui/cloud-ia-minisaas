variable "kubeconfig_path" {
  description = "Chemin vers le kubeconfig du cluster k3d ou Kubernetes cible."
  type        = string
  default     = "~/.kube/config"
}

variable "base_domain" {
  description = "Domaine local/cloud utilise pour le routage multi-tenant Traefik."
  type        = string
  default     = "localtest.me"
}

variable "initial_tenants" {
  description = "Locataires metiers provisionnes par defaut (Facturation & Comptabilite multi-secteurs)."
  type = map(object({
    cost_center = string
    cpu_request = string
    cpu_limit   = string
    ram_request = string
    ram_limit   = string
    max_pods    = optional(number, 6)
  }))
  default = {
    societe-ee = {
      cost_center = "cc-ee-01"
      cpu_request = "500m"
      cpu_limit   = "1000m"
      ram_request = "512Mi"
      ram_limit   = "1Gi"
      max_pods    = 6
    }
    telecom-a = {
      cost_center = "cc-tel-01"
      cpu_request = "750m"
      cpu_limit   = "1500m"
      ram_request = "768Mi"
      ram_limit   = "1536Mi"
      max_pods    = 8
    }
    restaurant-b = {
      cost_center = "cc-resto-01"
      cpu_request = "500m"
      cpu_limit   = "1000m"
      ram_request = "512Mi"
      ram_limit   = "1Gi"
      max_pods    = 6
    }
  }
}

variable "extra_tenants" {
  description = "Locataires supplementaires injectes dynamiquement (ex: onboarding live tenant-cabinet-audit-c)."
  type = map(object({
    cost_center = string
    cpu_request = string
    cpu_limit   = string
    ram_request = string
    ram_limit   = string
    max_pods    = optional(number, 6)
  }))
  default = {}
}
