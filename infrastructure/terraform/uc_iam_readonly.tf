 locals {
  uc_readonly_role_arn = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/${var.uc_iam_readonly_role_name}"
}

# Trust policy: initially uses placeholder external ID.
# We will replace it after creating the storage credential.
data "aws_iam_policy_document" "uc_assume_readonly_role" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type = "AWS"
      identifiers = concat(
        [local.databricks_uc_principal],
        var.uc_storage_readonly_credential_external_id == "0000" ? [] : [local.uc_readonly_role_arn]
      )
    }

    condition {
      test     = "StringEquals"
      variable = "sts:ExternalId"
      values   = [var.uc_storage_readonly_credential_external_id]
    }
  }
}

resource "aws_iam_role" "databricks_uc_readonly" {
  name               = var.uc_iam_readonly_role_name
  assume_role_policy = data.aws_iam_policy_document.uc_assume_readonly_role.json

  description = "Allows Databricks Unity Catalog to access IBMS telemetry S3 data"
}

# Read-only access to telemetry objects.
data "aws_iam_policy_document" "uc_s3_readonly" {
  statement {
    sid    = "BucketReadAccess"
    effect = "Allow"

    actions = [
      "s3:ListBucket",
      "s3:GetBucketLocation"
    ]

    resources = [
      "arn:${data.aws_partition.current.partition}:s3:::${var.telemetry_bucket_name}"
    ]
  }

  statement {
    sid    = "ObjectReadAccess"
    effect = "Allow"

    actions = [
      "s3:GetObject"
    ]

    resources = [
      "arn:${data.aws_partition.current.partition}:s3:::${var.telemetry_bucket_name}/raw/telemetry/*"
    ]
  }

  statement {
    sid       = "AllowSelfAssume"
    effect    = "Allow"
    actions   = ["sts:AssumeRole"]
    resources = ["arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/ibms-databricks-uc-readonly-role"]
  }
}



resource "aws_iam_policy" "uc_s3_readonly" {
  name        = "${var.uc_iam_readonly_role_name}-policy"
  description = "Read access to IBMS telemetry S3 prefix"
  policy      = data.aws_iam_policy_document.uc_s3_readonly.json
}

resource "aws_iam_role_policy_attachment" "uc_s3_readonly" {
  role       = aws_iam_role.databricks_uc_readonly.name
  policy_arn = aws_iam_policy.uc_s3_readonly.arn
}

