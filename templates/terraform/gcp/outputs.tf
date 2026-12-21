output "network_name" {
  value       = google_compute_network.main.name
  description = "VPC network hosting the app subnet."
}

output "bucket_name" {
  value       = google_storage_bucket.app.name
  description = "Private, versioned object storage bucket."
}

output "db_connection_name" {
  value       = google_sql_database_instance.postgres.connection_name
  description = "Cloud SQL connection name (private IP only)."
}

output "gke_cluster_name" {
  value       = google_container_cluster.main.name
  description = "GKE cluster name."
}

output "secret_id" {
  value       = google_secret_manager_secret.app.secret_id
  description = "Secret Manager secret ID (no version value stored here)."
}
