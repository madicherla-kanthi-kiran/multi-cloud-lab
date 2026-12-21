output "vpc_id" {
  value       = aws_vpc.main.id
  description = "VPC hosting the private subnets."
}

output "bucket_name" {
  value       = aws_s3_bucket.app.bucket
  description = "Private, versioned, encrypted object storage bucket."
}

output "db_endpoint" {
  value       = aws_db_instance.postgres.endpoint
  description = "RDS PostgreSQL endpoint (private subnets only)."
}

output "eks_cluster_name" {
  value       = aws_eks_cluster.main.name
  description = "EKS cluster name; node groups are left as an exercise."
}

output "secret_arn" {
  value       = aws_secretsmanager_secret.app.arn
  description = "Secrets Manager secret container ARN (no value stored here)."
}
