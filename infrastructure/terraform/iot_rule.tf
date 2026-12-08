
resource "aws_iot_topic_rule" "telemetry_to_s3" {
  name        = "ibms_telemetry_to_s3"
  description = "Routes IBMS device telemetry to S3"
  enabled     = true

  sql_version = "2016-03-23"

  sql = <<-SQL
    SELECT
      *,
      topic() AS mqtt_topic,
      timestamp() AS received_at
    FROM '${var.telemetry_topic}'
  SQL

  s3 {
    bucket_name = aws_s3_bucket.telemetry.bucket
    key         = "raw/telemetry/$${timestamp()}-$${newuuid()}.json"
    role_arn    = aws_iam_role.iot_s3_role.arn
  }

  tags = local.common_tags

  depends_on = [
    aws_iam_role_policy.iot_s3_write,
    aws_s3_bucket_public_access_block.telemetry
  ]
}
