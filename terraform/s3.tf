# terraform/s3.tf

# Bucket for data (raw, cleaned, processed) and scripts
resource "aws_s3_bucket" "data_bucket" {
  bucket = "${var.project_name}-data-${random_string.suffix.result}"
}

resource "aws_s3_bucket_ownership_controls" "data_bucket_ownership" {
  bucket = aws_s3_bucket.data_bucket.id
  rule {
    object_ownership = "BucketOwnerPreferred"
  }
}

# Bucket for SageMaker model artifacts
resource "aws_s3_bucket" "artifacts_bucket" {
  bucket = "${var.project_name}-artifacts-${random_string.suffix.result}"
}

resource "aws_s3_bucket_ownership_controls" "artifacts_bucket_ownership" {
  bucket = aws_s3_bucket.artifacts_bucket.id
  rule {
    object_ownership = "BucketOwnerPreferred"
  }
}

# Upload Glue job scripts to the S3 data bucket
resource "aws_s3_object" "clean_data_script" {
  bucket = aws_s3_bucket.data_bucket.id
  key    = "scripts/clean_data.py"
  source = "../scripts/clean_data.py"
  etag   = filemd5("../scripts/clean_data.py")
}

resource "aws_s3_object" "process_data_script" {
  bucket = aws_s3_bucket.data_bucket.id
  key    = "scripts/process_data.py"
  source = "../scripts/process_data.py"
  etag   = filemd5("../scripts/process_data.py")
}
