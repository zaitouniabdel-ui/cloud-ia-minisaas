output "namespace_name" {
  value = kubernetes_namespace.this.metadata[0].name
}

output "app_url" {
  value = "https://tenant-${var.tenant_id}.${var.base_domain}"
}

output "bucket_hot" {
  value = local.bucket_hot
}

output "bucket_cold" {
  value = local.bucket_cold
}

output "bucket_quarantine" {
  value = local.bucket_quarantine
}
