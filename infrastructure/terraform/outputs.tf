output "vpc_id" {
  description = "ID of the IoT platform VPC"
  value       = aws_vpc.iot.id
}

output "vpc_cidr" {
  description = "CIDR block of the IoT platform VPC"
  value       = aws_vpc.iot.cidr_block
}

output "msk_subnet_ids" {
  description = "Subnet IDs used for MSK"
  value       = aws_subnet.msk[*].id
}

output "msk_security_group_id" {
  description = "Security group ID for MSK"
  value       = aws_security_group.msk.id
}


output "telemetry_bucket_name" {
  value = aws_s3_bucket.telemetry.bucket
}

output "iot_s3_role_arn" {
  value = aws_iam_role.iot_s3_role.arn
}

output "iot_rule_name" {
  value = aws_iot_topic_rule.telemetry_to_s3.name
}

output "aws_region" {
  value = var.aws_region
}

output "iot_thing_name" {
  value = aws_iot_thing.device.name
}

output "device_certificate_arn" {
  value = aws_iot_certificate.device.arn
}

output "device_certificate_pem" {
  value     = aws_iot_certificate.device.certificate_pem
  sensitive = true
}

output "uc_iam_role_arn" {
  description = "IAM role ARN to register as a Databricks storage credential"
  value       = aws_iam_role.databricks_uc.arn
}
