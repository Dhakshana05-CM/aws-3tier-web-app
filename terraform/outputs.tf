output "alb_dns_name" {
  description = "Open this URL in browser to access the app once deployed"
  value       = aws_lb.app_alb.dns_name
}

output "rds_endpoint" {
  value = aws_db_instance.mysql.address
}

output "vpc_id" {
  value = aws_vpc.main.id
}
