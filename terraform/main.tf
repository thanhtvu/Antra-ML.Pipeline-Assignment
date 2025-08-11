
# terraform/main.tf
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# Generate a random suffix to ensure bucket names are unique
resource "random_string" "suffix" {
  length  = 8
  special = false
  upper   = false
}

# Define a data source to get the current AWS account ID and region
data "aws_caller_identity" "current" {}
data "aws_region" "current" {}