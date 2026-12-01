variable "aws_region" {
  description = "AWS region to deploy infrastructure into"
  type        = string
  default     = "ap-southeast-1"
}

variable "project_name" {
  description = "Project prefix for AWS resource naming"
  type        = string
  default     = "microservices-devops"
}

variable "environment" {
  description = "Deployment environment label"
  type        = string
  default     = "dev"
}

variable "instance_type" {
  description = "EC2 instance type (t3.small recommended for 3 services + MySQL + monitoring)"
  type        = string
  default     = "t3.small"
}

variable "allowed_ssh_cidr" {
  description = "Restricted CIDR block allowed to SSH (port 22) into EC2. Never use 0.0.0.0/0."
  type        = string

  validation {
    condition     = var.allowed_ssh_cidr != "0.0.0.0/0"
    error_message = "allowed_ssh_cidr must be restricted to your approved IP/CIDR, not 0.0.0.0/0."
  }
}

variable "allowed_admin_cidr" {
  description = "Restricted CIDR block allowed to access Grafana (3000) and Prometheus (9090). Never use 0.0.0.0/0."
  type        = string

  validation {
    condition     = var.allowed_admin_cidr != "0.0.0.0/0"
    error_message = "allowed_admin_cidr must be restricted to your approved IP/CIDR, not 0.0.0.0/0."
  }
}

variable "ssh_public_key_path" {
  description = "Path to existing SSH public key for EC2 key pair"
  type        = string
  default     = "~/.ssh/id_rsa.pub"
}

variable "ebs_volume_size" {
  description = "Root EBS volume size in GiB"
  type        = number
  default     = 20
}

variable "create_budget_alert" {
  description = "Whether to provision an AWS monthly cost budget alert"
  type        = bool
  default     = false
}

variable "monthly_budget_limit_usd" {
  description = "Monthly AWS budget threshold in USD"
  type        = string
  default     = "15"
}

variable "alert_email" {
  description = "Email address for AWS budget notifications (required if create_budget_alert = true)"
  type        = string
  default     = ""
}
