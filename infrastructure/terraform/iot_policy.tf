resource "aws_iot_policy" "device" {
  name = "${local.name_prefix}-device-policy"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"
        Action = [
          "iot:Connect"
        ]

        Resource = [
          "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:client/${var.iot_thing_name}"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "iot:Publish"
        ]

        Resource = [
          "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topic/ibms/devices/${var.device_id}/telemetry"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "iot:Subscribe"
        ]

        Resource = [
          "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topicfilter/ibms/devices/${var.device_id}/command"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "iot:Receive"
        ]

        Resource = [
          "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:topic/ibms/devices/${var.device_id}/command"
        ]
      }
    ]
  })

  tags = local.common_tags
}