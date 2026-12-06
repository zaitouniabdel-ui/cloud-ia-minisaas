variable "tenant_id" {
  description = "Identifiant unique du locataire (slug minuscule alphanumerique)."
  type        = string
  validation {
    condition     = can(regex("^[a-z0-9-]+$", var.tenant_id))
    error_message = "tenant_id doit contenir uniquement des minuscules, chiffres ou tirets."
  }
}

variable "cost_center" {
  description = "Code centre de cout FinOps FOCUS obligatoire."
  type        = string
}

variable "base_domain" {
  description = "Domaine racine pour le routage Traefik Ingress."
  type        = string
  default     = "localtest.me"
}

variable "cpu_request" {
  type    = string
  default = "500m"
}

variable "cpu_limit" {
  type    = string
  default = "1000m"
}

variable "ram_request" {
  type    = string
  default = "512Mi"
}

variable "ram_limit" {
  type    = string
  default = "1Gi"
}

variable "max_pods" {
  type    = number
  default = 6
}
