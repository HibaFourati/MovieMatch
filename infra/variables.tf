variable "resource_group_name" {
  description = "Nom du groupe de ressources MovieMatch"
  type        = string
  default     = "rg-moviematch-dev"
}

variable "resource_group_location" {
  description = "Region du groupe de ressources"
  type        = string
  default     = "France Central"
}

variable "app_location" {
  description = "Region des services Azure MovieMatch"
  type        = string
  default     = "Denmark East"
}

variable "app_service_plan_name" {
  description = "Nom du plan App Service"
  type        = string
  default     = "asp-moviematch-dev"
}

variable "api_name" {
  description = "Nom de l'application backend"
  type        = string
  default     = "app-moviematch-dev-api-26x"
}

variable "storage_account_name" {
  description = "Nom du compte de stockage du frontend"
  type        = string
  default     = "stmoviematchweb26x"
}
