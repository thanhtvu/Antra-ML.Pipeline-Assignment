
# terraform/glue.tf

# Glue Job 1: Clean Data
resource "aws_glue_job" "clean_data_job" {
  name     = "${var.project_name}-clean-data-job"
  role_arn = aws_iam_role.glue_role.arn
  command {
    name            = "glueetl"
    script_location = "s3://${aws_s3_bucket.data_bucket.id}/${aws_s3_object.clean_data_script.key}"
    python_version  = "3"
  }
  default_arguments = {
    "--S3_INPUT_PATH"  = "s3://${aws_s3_bucket.data_bucket.id}/raw/"
    "--S3_OUTPUT_PATH" = "s3://${aws_s3_bucket.data_bucket.id}/cleaned/"
  }
  worker_type        = "G.1X"
  number_of_workers  = 2
  glue_version       = "3.0"
}

# Glue Job 2: Process Data
resource "aws_glue_job" "process_data_job" {
  name     = "${var.project_name}-process-data-job"
  role_arn = aws_iam_role.glue_role.arn
  command {
    name            = "glueetl"
    script_location = "s3://${aws_s3_bucket.data_bucket.id}/${aws_s3_object.process_data_script.key}"
    python_version  = "3"
  }
  default_arguments = {
    "--S3_INPUT_PATH"  = "s3://${aws_s3_bucket.data_bucket.id}/cleaned/"
    "--S3_OUTPUT_PATH" = "s3://${aws_s3_bucket.data_bucket.id}/processed/"
  }
  worker_type        = "G.1X"
  number_of_workers  = 2
  glue_version       = "3.0"
}

# Glue Trigger: Start Job 2 after Job 1 succeeds
resource "aws_glue_trigger" "job1_to_job2_trigger" {
  name = "${var.project_name}-success-trigger"
  type = "CONDITIONAL"
  actions {
    job_name = aws_glue_job.process_data_job.name
  }
  predicate {
    conditions {
      job_name    = aws_glue_job.clean_data_job.name
      state       = "SUCCEEDED"
      logical_operator = "EQUALS"
    }
  }
  enabled = true
}