variable "project_name" {
  type        = string
  description = "Short lowercase project name used in resource names."
  default     = "multicloud-lab"
}

variable "environment" {
  type        = string
  description = "Environment label, for example dev or prod."
  default     = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be dev, staging or prod."
  }
}

variable "location" {
  type        = string
  description = "Azure region. Choose near your users; check data-residency needs."
  default     = "centralindia"
}

variable "tenant_id" {
  type        = string
  description = "Microsoft Entra tenant ID for Key Vault. Supply at run time; no default."
  # No default on purpose.
}

variable "db_username" {
  type        = string
  description = "Database admin username."
  default     = "app_admin"
}

variable "db_password" {
  type        = string
  description = "Database admin password. Supply via TF_VAR_db_password or a vault; never commit it."
  sensitive   = true
  # No default on purpose.
}
