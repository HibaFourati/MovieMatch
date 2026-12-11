resource "azurerm_storage_account" "frontend" {
  name                     = "stmoviematchdevc9ca"
  resource_group_name      = azurerm_resource_group.moviematch.name
  location                 = "Denmark East"
  account_tier             = "Standard"
  account_replication_type = "LRS"
}

resource "azurerm_storage_account_static_website" "frontend" {
  storage_account_id = azurerm_storage_account.frontend.id
  index_document     = "index.html"
  error_404_document = "index.html"
}
