
data "aws_iam_policy_document" "iot_assume_role" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["iot.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "aws:SourceAccount"
      values   = [data.aws_caller_identity.current.account_id]
    }

    condition {
      test     = "ArnLike"
      variable = "aws:SourceArn"
      values = [
        "arn:aws:iot:${var.aws_region}:${data.aws_caller_identity.current.account_id}:rule/*"
      ]
    }
  }
}

resource "aws_iam_role" "iot_s3_role" {
  name               = "${local.name_prefix}-iot-s3-role"
  assume_role_policy = data.aws_iam_policy_document.iot_assume_role.json

  tags = local.common_tags
}

data "aws_iam_policy_document" "iot_s3_write" {
  statement {
    effect = "Allow"

    actions = [
      "s3:PutObject"
    ]

    resources = [
      "${aws_s3_bucket.telemetry.arn}/*"
    ]
  }
}

resource "aws_iam_role_policy" "iot_s3_write" {
  name   = "${local.name_prefix}-iot-s3-write"
  role   = aws_iam_role.iot_s3_role.id
  policy = data.aws_iam_policy_document.iot_s3_write.json
}
