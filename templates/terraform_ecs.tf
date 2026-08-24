# Production-oriented ECS/Fargate template.
# Review VPC, subnets, security groups, ALB and IAM before applying.
# This application only generates guidance; it never runs terraform apply.

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" { region = var.aws_region }

variable "aws_region" { type = string default = "ap-south-1" }
variable "application_name" { type = string default = "platform-engineering-app" }
variable "container_image" {
  description = "Prefer an immutable image URI tagged with a Git SHA."
  type = string
}
variable "container_port" { type = number default = 8000 }

resource "aws_ecr_repository" "app" {
  name                 = var.application_name
  image_tag_mutability = "IMMUTABLE"
  image_scanning_configuration { scan_on_push = true }
  encryption_configuration { encryption_type = "AES256" }
}

resource "aws_cloudwatch_log_group" "app" {
  name = "/ecs/${var.application_name}"
  retention_in_days = 30
}

resource "aws_ecs_cluster" "app" {
  name = "${var.application_name}-cluster"
  setting { name = "containerInsights" value = "enabled" }
}

resource "aws_iam_role" "task_execution" {
  name = "${var.application_name}-execution-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = "Allow"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
      Action = "sts:AssumeRole"
    }]
  })
}

resource "aws_iam_role_policy_attachment" "task_execution" {
  role       = aws_iam_role.task_execution.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AmazonECSTaskExecutionRolePolicy"
}

resource "aws_ecs_task_definition" "app" {
  family = var.application_name
  requires_compatibilities = ["FARGATE"]
  network_mode = "awsvpc"
  cpu = "512"
  memory = "1024"
  execution_role_arn = aws_iam_role.task_execution.arn

  container_definitions = jsonencode([{
    name = var.application_name
    image = var.container_image
    essential = true

    portMappings = [{
      containerPort = var.container_port
      protocol = "tcp"
    }]

    healthCheck = {
      command = ["CMD-SHELL", "curl -f http://localhost:${var.container_port}/health || exit 1"]
      interval = 30
      timeout = 5
      retries = 3
      startPeriod = 30
    }

    logConfiguration = {
      logDriver = "awslogs"
      options = {
        awslogs-group = aws_cloudwatch_log_group.app.name
        awslogs-region = var.aws_region
        awslogs-stream-prefix = "app"
      }
    }
  }])
}

# Add your approved:
# - private subnets
# - security group
# - Application Load Balancer + target group
# - ECS service with deployment circuit breaker
# - autoscaling
# - CloudWatch alarms for 5xx/latency/CPU/memory
# - Secrets Manager references
