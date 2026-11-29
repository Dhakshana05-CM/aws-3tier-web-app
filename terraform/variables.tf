variable "aws_region" {
  default = "ap-south-1"
}

variable "project_name" {
  default = "emp-directory"
}

variable "vpc_cidr" {
  default = "10.0.0.0/16"
}

variable "db_username" {
  default = "admin"
}

variable "db_password" {
  description = "RDS master password - set via terraform.tfvars, do not hardcode"
  type        = string
  sensitive   = true
}

variable "key_pair_name" {
  description = "Existing EC2 key pair name for SSH access"
  type        = string
}

variable "instance_type" {
  default = "t3.micro"
}
