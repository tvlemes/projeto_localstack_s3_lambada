resource "aws_s3_bucket" "meu_bucket" {
  bucket = "bucket-netflix"
  acl    = "private" # acl está depreciado mas não gera erro
}