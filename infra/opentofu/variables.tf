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
  description = "Locataires provisionnes par defaut lors du bootstrap Sprint 1."
  type = map(object({
    cost_center = string
    cpu_request = string
    cpu_limit   = string
    ram_request = string
    ram_limit   = string
    max_pods    = optional(number, 6)
  }))
  default = {
    finance = {
      cost_center = "cc-fin-01"
      cpu_request = "500m"
      cpu_limit   = "1000m"
      ram_request = "512Mi"
      ram_limit   = "1Gi"
      max_pods    = 6
    }
    tech = {
      cost_center = "cc-tech-01"
      cpu_request = "500m"
      cpu_limit   = "1000m"
      ram_request = "512Mi"
      ram_limit   = "1Gi"
      max_pods    = 6
    }
  }
}

variable "extra_tenants" {
  description = "Locataires supplementaires injectes dynamiquement (ex: onboarding live tenant-audit)."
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
