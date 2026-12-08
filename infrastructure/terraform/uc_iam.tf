
data "aws_partition" "current" {}

locals {
  uc_role_arn = "arn:${data.aws_partition.current.partition}:iam::${data.aws_caller_identity.current.account_id}:role/${var.uc_iam_role_name}"

  databricks_uc_principal = "arn:aws:iam::414351767826:role/unity-catalog-prod-UCMasterRole-14S5ZJVKOTYTL"

  telemetry_prefix_arn = "arn:${data.aws_partition.current.partition}:s3:::${var.telemetry_bucket_name}/raw/telemetry/*"

}

# Trust policy: initially uses placeholder external ID.
# We will replace it after creating the storage credential.
data "aws_iam_policy_document" "uc_assume_role" {
  statement {
    effect  = "Allow"
    actions = ["sts:AssumeRole"]

    principals {
      type = "AWS"
      identifiers = concat(
        [local.databricks_uc_principal],
        var.uc_storage_credential_external_id == "0000" ? [] : [local.uc_role_arn]
      )
    }

    condition {
      test     = "StringEquals"
      variable = "sts:ExternalId"
      values   = [var.uc_storage_credential_external_id]
    }
  }
}

resource "aws_iam_role" "databricks_uc" {
  name               = var.uc_iam_role_name
  assume_role_policy = data.aws_iam_policy_document.uc_assume_role.json

  description = "Allows Databricks Unity Catalog to access IBMS telemetry S3 data"
}

# Read-only access to telemetry objects.
data "aws_iam_policy_document" "uc_s3_access" {

  # Bucket-level permissions
  statement {
    sid    = "BucketAccess"
    effect = "Allow"

    actions = [
      "s3:ListBucket",
      "s3:GetBucketLocation",
      "s3:ListBucketMultipartUploads"
    ]

    resources = [
      "arn:${data.aws_partition.current.partition}:s3:::${var.telemetry_bucket_name}",
      "arn:aws:s3:::${var.telemetry_bucket_name}/uc-managed/*"
    ]
  }

  # Object-level permissions
  statement {
    sid    = "ObjectReadWriteDelete"
    effect = "Allow"

    actions = [
      "s3:GetObject",
      "s3:PutObject",
      "s3:DeleteObject",
      "s3:ListMultipartUploadParts",
      "s3:AbortMultipartUpload"
    ]

    resources = [
      local.telemetry_prefix_arn,
      "arn:aws:s3:::${var.telemetry_bucket_name}/uc-managed/*"
    ]
  }

  # Required for the IAM role to assume itself
  statement {
    sid       = "AllowSelfAssume"
    effect    = "Allow"
    actions   = ["sts:AssumeRole"]
    resources = [local.uc_role_arn]
  }
}


resource "aws_iam_policy" "uc_s3_access" {
  name        = "${var.uc_iam_role_name}-policy"
  description = "Read access to IBMS telemetry S3 prefix"
  policy      = data.aws_iam_policy_document.uc_s3_access.json
}

resource "aws_iam_role_policy_attachment" "uc_s3_access" {
  role       = aws_iam_role.databricks_uc.name
  policy_arn = aws_iam_policy.uc_s3_access.arn
}

