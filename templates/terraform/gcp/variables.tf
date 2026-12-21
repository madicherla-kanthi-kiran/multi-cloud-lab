variable "project_id" {
  type        = string
  description = "GCP project ID. Supply at run time; no default."
  # No default on purpose.
}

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

variable "region" {
  type        = string
  description = "GCP region. Choose near your users; check data-residency needs."
  default     = "asia-south1"
}

variable "high_availability" {
  type        = bool
  description = "Run a regional Cloud SQL standby (costs more)."
  default     = false
}

variable "db_username" {
  type        = string
  description = "Database user name."
  default     = "app_admin"
}

variable "db_password" {
  type        = string
  description = "Database user password. Supply via TF_VAR_db_password or a vault; never commit it."
  sensitive   = true
  # No default on purpose.
}
