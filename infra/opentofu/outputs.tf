output "platform_namespaces" {
  description = "Namespaces mutualises du plan de controle plateforme."
  value       = sort(keys(kubernetes_namespace.platform))
}

output "provisioned_tenants" {
  description = "Synthese des locataires provisionnes (namespace, URL, buckets S3)."
  value = {
    for k, mod in module.tenants : k => {
      namespace         = mod.namespace_name
      app_url           = mod.app_url
      bucket_hot        = mod.bucket_hot
      bucket_cold       = mod.bucket_cold
      bucket_quarantine = mod.bucket_quarantine
    }
  }
}
