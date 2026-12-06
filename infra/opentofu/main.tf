locals {
  platform_namespaces = {
    "platform-core" = "cc-platform-core"
    "platform-data" = "cc-platform-data"
    "ai-platform"   = "cc-platform-ai"
    "finops-ml"     = "cc-platform-finops"
    "monitoring"    = "cc-platform-obs"
  }

  all_tenants = merge(var.initial_tenants, var.extra_tenants)
}

resource "kubernetes_namespace" "platform" {
  for_each = local.platform_namespaces

  metadata {
    name = each.key
    labels = {
      "finops.cloud/tenant"      = "platform"
      "finops.cloud/cost-center" = each.value
      "finops.cloud/managed-by"  = "opentofu"
      "clia.security/zone"       = "shared-control-plane"
    }
  }
}

module "tenants" {
  source   = "./modules/tenant"
  for_each = local.all_tenants

  tenant_id   = each.key
  cost_center = each.value.cost_center
  base_domain = var.base_domain
  cpu_request = each.value.cpu_request
  cpu_limit   = each.value.cpu_limit
  ram_request = each.value.ram_request
  ram_limit   = each.value.ram_limit
  max_pods    = each.value.max_pods

  depends_on = [kubernetes_namespace.platform]
}
