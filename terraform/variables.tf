
# terraform/variables.tf
variable "aws_region" {
  description = "The AWS region to deploy resources."
  type        = string
  default     = "us-east-2"
}

variable "project_name" {
  description = "A unique name for the project to prefix resources."
  type        = string
  default     = "ml-pipeline"
}