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
  description = "AWS region. Choose near your users; check data-residency needs."
  default     = "ap-south-1"
}

variable "multi_az" {
  type        = bool
  description = "Run a synchronous RDS standby in a second zone (costs more)."
  default     = false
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
