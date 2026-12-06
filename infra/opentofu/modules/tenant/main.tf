locals {
  namespace_name    = "tenant-${var.tenant_id}"
  bucket_hot        = "tenant-${var.tenant_id}-hot"
  bucket_cold       = "tenant-${var.tenant_id}-cold"
  bucket_quarantine = "tenant-${var.tenant_id}-quarantine"

  common_labels = {
    "finops.cloud/tenant"      = var.tenant_id
    "finops.cloud/cost-center" = var.cost_center
    "finops.cloud/managed-by"  = "opentofu"
    "clia.security/zone"       = "tenant-isolated"
  }
}

resource "kubernetes_namespace" "this" {
  metadata {
    name   = local.namespace_name
    labels = local.common_labels
  }
}

resource "kubernetes_service_account" "tenant_workload" {
  metadata {
    name      = "sa-${var.tenant_id}"
    namespace = kubernetes_namespace.this.metadata[0].name
    labels    = local.common_labels
  }
  automount_service_account_token = false
}

resource "kubernetes_resource_quota" "this" {
  metadata {
    name      = "quota-${var.tenant_id}"
    namespace = kubernetes_namespace.this.metadata[0].name
    labels    = local.common_labels
  }

  spec {
    hard = {
      "requests.cpu"    = var.cpu_request
      "requests.memory" = var.ram_request
      "limits.cpu"      = var.cpu_limit
      "limits.memory"   = var.ram_limit
      "pods"            = tostring(var.max_pods)
    }
  }
}

resource "kubernetes_limit_range" "this" {
  metadata {
    name      = "limits-${var.tenant_id}"
    namespace = kubernetes_namespace.this.metadata[0].name
    labels    = local.common_labels
  }

  spec {
    limit {
      type = "Container"
      default = {
        cpu    = "250m"
        memory = "256Mi"
      }
      default_request = {
        cpu    = "100m"
        memory = "128Mi"
      }
      max = {
        cpu    = var.cpu_limit
        memory = var.ram_limit
      }
    }
  }
}

resource "kubernetes_network_policy" "zero_trust_isolation" {
  metadata {
    name      = "zero-trust-tenant-isolation"
    namespace = kubernetes_namespace.this.metadata[0].name
    labels    = local.common_labels
  }

  spec {
    pod_selector {}
    policy_types = ["Ingress", "Egress"]

    # Autorise uniquement l'Ingress Traefik (kube-system) et les pods du meme locataire
    ingress {
      from {
        namespace_selector {
          match_labels = {
            "kubernetes.io/metadata.name" = "kube-system"
          }
        }
      }
      from {
        pod_selector {}
      }
    }

    # Autorise uniquement DNS, Stockage S3/Bus (platform-data) et IAM/DB (platform-core)
    egress {
      to {
        namespace_selector {
          match_labels = {
            "kubernetes.io/metadata.name" = "kube-system"
          }
        }
      }
      ports {
        port     = "53"
        protocol = "UDP"
      }
      ports {
        port     = "53"
        protocol = "TCP"
      }
    }

    egress {
      to {
        namespace_selector {
          match_labels = {
            "kubernetes.io/metadata.name" = "platform-data"
          }
        }
      }
      to {
        namespace_selector {
          match_labels = {
            "kubernetes.io/metadata.name" = "platform-core"
          }
        }
      }
    }
  }
}

resource "kubernetes_config_map" "tenant_context" {
  metadata {
    name      = "tenant-context"
    namespace = kubernetes_namespace.this.metadata[0].name
    labels    = local.common_labels
  }

  data = {
    TENANT_ID            = var.tenant_id
    COST_CENTER          = var.cost_center
    S3_ENDPOINT          = "http://minio.platform-data.svc.cluster.local:9000"
    S3_BUCKET_HOT        = local.bucket_hot
    S3_BUCKET_COLD       = local.bucket_cold
    S3_BUCKET_QUARANTINE = local.bucket_quarantine
    OIDC_ISSUER_URL      = "http://keycloak.platform-core.svc.cluster.local:8080/realms/clia-saas"
    APP_PUBLIC_HOST      = "tenant-${var.tenant_id}.${var.base_domain}"
  }
}
