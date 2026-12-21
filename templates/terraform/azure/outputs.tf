output "resource_group_name" {
  value       = azurerm_resource_group.main.name
  description = "Resource group holding every template resource."
}

output "storage_account_name" {
  value       = azurerm_storage_account.app.name
  description = "Storage account with a private app-data container."
}

output "db_fqdn" {
  value       = azurerm_postgresql_flexible_server.main.fqdn
  description = "PostgreSQL Flexible Server hostname."
}

output "aks_cluster_name" {
  value       = azurerm_kubernetes_cluster.main.name
  description = "AKS cluster name."
}

output "key_vault_uri" {
  value       = azurerm_key_vault.main.vault_uri
  description = "Key Vault URI (secrets are added outside git)."
}
