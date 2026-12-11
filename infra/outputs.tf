output "resource_group" {
  description = "Nom du groupe de ressources"
  value       = azurerm_resource_group.moviematch.name
}

output "api_name" {
  description = "Nom de l App Service du backend"
  value       = azurerm_linux_web_app.api.name
}

output "api_url" {
  description = "Adresse publique du backend"
  value       = "https://${azurerm_linux_web_app.api.default_hostname}"
}

output "web_storage_name" {
  description = "Nom du compte de stockage du frontend"
  value       = azurerm_storage_account.frontend.name
}

output "web_url" {
  description = "Adresse publique du frontend"
  value       = azurerm_storage_account.frontend.primary_web_endpoint
}
