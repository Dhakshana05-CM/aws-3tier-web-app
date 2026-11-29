# Secure 3-Tier Web Application Infrastructure on AWS

An **Employee Directory** web application built with **Python Flask** and **MySQL**, deployed on a secure, multi-AZ **3-Tier AWS architecture** provisioned using **Terraform**.

## Architecture Overview

- **Web Tier (Public Subnets across 2 AZs):** Application Load Balancer (`aws_lb`) routing HTTP (port 80) traffic to healthy targets via `/health` checks.
- **App Tier (Private Subnets across 2 AZs):** Amazon Linux 2023 EC2 instances managed by an Auto Scaling Group (`min: 2`, `desired: 2`, `max: 4`, scaling at 60% average CPU utilization) running Flask via Gunicorn.
- **Database Tier (Private Subnets across 2 AZs):** Amazon RDS MySQL 8.0 (`db.t3.micro`), not publicly accessible, accepting port `3306` only from the App Tier Security Group.
- **Security & Networking:**
  - Custom VPC (`10.0.0.0/16`) with separate public, app-private, and db-private subnets across 2 Availability Zones, Internet Gateway, and NAT Gateway for private subnet outbound access.
  - Chained Security Groups (`alb_sg` → `app_sg` → `db_sg`) following least-privilege access.
  - EC2 IAM Role attached with `AmazonSSMManagedInstanceCore` (for Session Manager access without opening SSH port 22 to the internet) and `CloudWatchAgentServerPolicy`.

## Project Structure

```text
.
├── app/
│   ├── app.py                 # Flask application & MySQL integration
│   ├── requirements.txt       # Python dependencies (Flask, PyMySQL, Gunicorn)
│   └── templates/
│       └── index.html         # Web UI template
├── terraform/
│   ├── vpc.tf                 # VPC, subnets, IGW, NAT Gateway, route tables
│   ├── security_groups.tf     # ALB, App, and DB Security Groups
│   ├── iam.tf                 # Least-privilege IAM role for EC2 (SSM + CloudWatch)
│   ├── rds.tf                 # RDS MySQL instance & DB subnet group
│   ├── asg_alb.tf             # Launch Template, Auto Scaling Group, ALB, Target Group
│   ├── user_data.sh.tpl       # EC2 bootstrap script & systemd service setup
│   ├── variables.tf           # Input variables
│   └── outputs.tf             # ALB DNS name, RDS endpoint, VPC ID outputs
└── DEPLOYMENT_GUIDE.md        # Step-by-step deployment & verification guide
```

## Quick Start

1. Configure AWS CLI (`aws configure`) for region `ap-south-1` and create an EC2 key pair.
2. Create `terraform/terraform.tfvars` (excluded from Git via `.gitignore`):
   ```hcl
   db_password   = "YourStrongPassword123!"
   key_pair_name = "your-key-pair-name"
   ```
3. Provision infrastructure:
   ```bash
   cd terraform
   terraform init
   terraform plan
   terraform apply
   ```
4. Follow [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) to deploy the Flask app to the EC2 instances and test `http://<alb_dns_name>`.
5. Tear down resources after testing to avoid ongoing charges:
   ```bash
   terraform destroy
   ```
