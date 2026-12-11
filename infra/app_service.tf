resource "azurerm_service_plan" "api" {
  name                = "asp-moviematch-dev"
  resource_group_name = azurerm_resource_group.moviematch.name
  location            = "Denmark East"
  os_type             = "Linux"
  sku_name            = "F1"
}

resource "azurerm_linux_web_app" "api" {
  name                = "app-moviematch-dev-api"
  resource_group_name = azurerm_resource_group.moviematch.name
  location            = "Denmark East"
  service_plan_id     = azurerm_service_plan.api.id
  https_only          = true

  app_settings = {
    SCM_DO_BUILD_DURING_DEPLOYMENT = "true"
  }

  site_config {
    always_on        = false
    app_command_line = "python -m uvicorn backend.api:app --host 0.0.0.0 --port 8000"

    application_stack {
      python_version = "3.14"
    }
cors {
  allowed_origins = [
    trimsuffix(azurerm_storage_account.frontend.primary_web_endpoint, "/")
  ]
  support_credentials = false
}
  }
}
