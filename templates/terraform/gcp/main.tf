# CONCEPT TEMPLATE — learning reference only. Do not apply unchanged.
# No credentials are stored here; a real run would use your own GCP
# project, a reviewed plan, budget alerts and a remote state backend.
# Shape: VPC + subnet, Cloud Storage, Cloud SQL PostgreSQL, GKE,
# Secret Manager, a workload service account. Private service access
# for Cloud SQL and ingress are exercises noted in docs/using-templates.md.

terraform {
  required_version = ">= 1.5"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }
  # backend "gcs" { ... }  # configure remote state + locking before real use
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  name = "${var.project_name}-${var.environment}"
  labels = {
    project     = var.project_name
    environment = var.environment
    managed-by  = "terraform-concept-template"
  }
}

resource "google_compute_network" "main" {
  name                    = "vpc-${local.name}"
  auto_create_subnetworks = false
}

resource "google_compute_subnetwork" "app" {
  name          = "app-${var.region}"
  ip_cidr_range = "10.0.1.0/24"
  region        = var.region
  network       = google_compute_network.main.id
}

resource "google_storage_bucket" "app" {
  # Bucket names are globally unique; change before any real use.
  name                        = "${var.project_id}-${local.name}-app-data"
  location                    = var.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  labels                      = local.labels

  versioning {
    enabled = true
  }
}

resource "google_sql_database_instance" "postgres" {
  name                = "psql-${local.name}"
  database_version    = "POSTGRES_16"
  region              = var.region
  deletion_protection = true

  settings {
    tier              = "db-f1-micro" # concept size; measure before real use
    availability_type = var.high_availability ? "REGIONAL" : "ZONAL"
    user_labels       = local.labels

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
    }

    ip_configuration {
      # Private IP only. Private service access (VPC peering) must be
      # configured before this can be reached; see docs/using-templates.md.
      ipv4_enabled    = false
      private_network = google_compute_network.main.id
    }
  }
}

resource "google_sql_database" "app" {
  name     = "app"
  instance = google_sql_database_instance.postgres.name
}

resource "google_sql_user" "app" {
  name     = var.db_username
  instance = google_sql_database_instance.postgres.name
  password = var.db_password
}

resource "google_service_account" "workload" {
  account_id   = "${local.name}-workload"
  display_name = "Workload identity for ${local.name}"
  description  = "Pods impersonate this via Workload Identity; no key files."
}

resource "google_container_cluster" "main" {
  name     = "gke-${local.name}"
  location = var.region
  network  = google_compute_network.main.id
  subnetwork = google_compute_subnetwork.app.id

  # Manage node pools separately from the cluster.
  remove_default_node_pool = true
  initial_node_count       = 1
  deletion_protection      = true
  resource_labels          = local.labels

  workload_identity_config {
    workload_pool = "${var.project_id}.svc.id.goog"
  }
}

resource "google_container_node_pool" "app" {
  name       = "app"
  location   = var.region
  cluster    = google_container_cluster.main.name
  node_count = 2

  node_config {
    machine_type    = "e2-small" # concept size; measure before real use
    service_account = google_service_account.workload.email
    oauth_scopes    = ["https://www.googleapis.com/auth/cloud-platform"]
    labels          = local.labels
  }

  management {
    auto_repair  = true
    auto_upgrade = true
  }
}

resource "google_secret_manager_secret" "app" {
  secret_id = "${local.name}-app"
  labels    = local.labels

  replication {
    auto {}
  }
  # Secret versions are added outside git; none is defined here.
}
