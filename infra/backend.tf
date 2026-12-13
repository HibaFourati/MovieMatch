terraform {
  backend "azurerm" {
    resource_group_name  = "rg-moviematch-tfstate"
    storage_account_name = "stmoviematchtfstate26"
    container_name       = "tfstate"
    key                  = "moviematch.tfstate"
    use_azuread_auth     = true
    use_cli              = true
  }
}
