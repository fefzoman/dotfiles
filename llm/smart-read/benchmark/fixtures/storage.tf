variable "archive_after_days" {
  type    = number
  default = 90
}

resource "aws_s3_bucket_lifecycle_configuration" "archive" {
  bucket = aws_s3_bucket.reports.id
  rule {
    id     = "archive_reports"
    status = "Enabled"
    filter {}
    transition {
      days          = var.archive_after_days
      storage_class = "GLACIER"
    }
  }
}
