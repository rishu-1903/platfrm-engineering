from agent.tools import (
    get_platform_standards,
    recommend_architecture,
    generate_terraform_plan,
    get_terraform_template
)


# ==========================================================
# INTENT KEYWORDS
# ==========================================================

DEPLOYMENT_KEYWORDS = [
    "deploy",
    "deployment",
    "release",
    "containerize",
    "container",
    "architecture",
    "fastapi"
]


SECURITY_KEYWORDS = [
    "security",
    "secure",
    "secret",
    "secrets",
    "credential",
    "credentials",
    "password",
    "permission",
    "permissions",
    "access control",
    "least privilege",
    "iam"
]


MONITORING_KEYWORDS = [
    "monitor",
    "monitoring",
    "logging",
    "logs",
    "log",
    "observability",
    "metrics",
    "metric",
    "alerts",
    "alert",
    "health"
]


INFRASTRUCTURE_KEYWORDS = [
    "terraform",
    "infrastructure",
    "infrastructure as code",
    "iac",
    "provision",
    "provisioning",
    "resource",
    "resources"
]


# ==========================================================
# APPLICATION TYPE DETECTION
# ==========================================================

def detect_application_type(user_request):

    request = user_request.lower()

    if "python" in request:
        return "python"

    if "java" in request:
        return "java"

    if (
        "node.js" in request
        or "nodejs" in request
        or "node js" in request
    ):
        return "nodejs"

    if "javascript" in request:
        return "nodejs"

    if (
        "dotnet" in request
        or ".net" in request
        or "c#" in request
    ):
        return "dotnet"

    if (
        "go application" in request
        or "golang" in request
    ):
        return "go"

    return "python"


# ==========================================================
# ENVIRONMENT DETECTION
# ==========================================================

def detect_environment(user_request):

    request = user_request.lower()

    if (
        "production" in request
        or "prod" in request
    ):
        return "production"

    if (
        "staging" in request
        or "stage" in request
    ):
        return "staging"

    if (
        "testing" in request
        or "test environment" in request
    ):
        return "testing"

    if (
        "development" in request
        or "dev environment" in request
    ):
        return "development"

    return "development"


# ==========================================================
# SECURITY VALIDATION
# ==========================================================

def validate_security(
    user_request,
    environment
):

    request = user_request.lower()

    issues = []
    recommendations = []

    secret_keywords = [
        "hardcode password",
        "hardcoded password",
        "hardcode secret",
        "hardcoded secret",
        "password in code",
        "password in source",
        "api key in code",
        "api key in source",
        "secret in code",
        "credentials in code",
        "credential in code"
    ]

    for keyword in secret_keywords:

        if keyword in request:

            issues.append(
                "Potential hardcoded credentials or secrets detected."
            )

            recommendations.append(
                "Use AWS Secrets Manager instead of storing "
                "credentials in source code."
            )

            break

    permission_keywords = [
        "admin access",
        "administrator access",
        "full access",
        "all permissions",
        "root access",
        "allow everything",
        "wildcard permission"
    ]

    for keyword in permission_keywords:

        if keyword in request:

            issues.append(
                "Potential excessive permissions detected."
            )

            recommendations.append(
                "Follow the Principle of Least Privilege "
                "and grant only required permissions."
            )

            break

    if environment == "production":

        recommendations.append(
            "Use AWS Secrets Manager for sensitive configuration."
        )

        recommendations.append(
            "Apply Least Privilege access control."
        )

        recommendations.append(
            "Enable monitoring and logging."
        )

        recommendations.append(
            "Use health checks for production workloads."
        )

    if not recommendations:

        recommendations.extend([
            "Do not hardcode passwords or API keys.",
            "Use AWS Secrets Manager for secrets.",
            "Follow the Principle of Least Privilege."
        ])

    if issues:
        status = "WARNING"
    else:
        status = "PASS"

    return {
        "status": status,
        "issues": issues,
        "recommendations": recommendations
    }


# ==========================================================
# MONITORING INTELLIGENCE
# ==========================================================

def get_monitoring_recommendation(
    application_type,
    environment
):

    monitoring = {

        "service": "Amazon CloudWatch",

        "logging": [
            "Application logs",
            "Container logs",
            "CloudWatch Logs"
        ],

        "metrics": [
            "CPU utilization",
            "Memory utilization"
        ]
    }

    if environment == "development":

        monitoring["recommended_metrics"] = [
            "CPU utilization",
            "Memory utilization",
            "Application errors"
        ]

        monitoring["alerts"] = [
            "Application error alerts"
        ]

        monitoring["recommendation"] = (
            "Use basic CloudWatch logging and metrics "
            "for development workloads."
        )

    elif environment == "testing":

        monitoring["recommended_metrics"] = [
            "CPU utilization",
            "Memory utilization",
            "Application errors",
            "Request latency"
        ]

        monitoring["alerts"] = [
            "Application error alerts",
            "High CPU alerts"
        ]

        monitoring["recommendation"] = (
            "Use CloudWatch logs, application metrics "
            "and basic alerts to validate application "
            "behaviour before production."
        )

    elif environment == "staging":

        monitoring["recommended_metrics"] = [
            "CPU utilization",
            "Memory utilization",
            "Application errors",
            "Request latency",
            "Container health"
        ]

        monitoring["alerts"] = [
            "High CPU alerts",
            "High memory alerts",
            "Application error alerts",
            "Health check alerts"
        ]

        monitoring["recommendation"] = (
            "Use production-like monitoring in staging "
            "to identify issues before release."
        )

    elif environment == "production":

        monitoring["recommended_metrics"] = [
            "CPU utilization",
            "Memory utilization",
            "Application errors",
            "Request latency",
            "Container health",
            "Service availability"
        ]

        monitoring["alerts"] = [
            "High CPU alerts",
            "High memory alerts",
            "Application error alerts",
            "High latency alerts",
            "Health check alerts",
            "Service availability alerts"
        ]

        monitoring["recommendation"] = (
            "Use comprehensive CloudWatch monitoring "
            "with centralized logs, application metrics, "
            "health checks and production alerts."
        )

    else:

        monitoring["recommended_metrics"] = [
            "CPU utilization",
            "Memory utilization",
            "Application errors"
        ]

        monitoring["alerts"] = [
            "Application error alerts"
        ]

        monitoring["recommendation"] = (
            "Use CloudWatch for centralized logging "
            "and basic application monitoring."
        )

    return monitoring


# ==========================================================
# INFRASTRUCTURE RECOMMENDATION
# ==========================================================

def get_infrastructure_recommendation(
    application_type,
    environment
):

    base_resources = [
        "Amazon ECR",
        "Amazon ECS",
        "Amazon CloudWatch",
        "Terraform"
    ]

    if environment == "production":

        production_resources = [
            "Amazon ECR",
            "Amazon ECS Fargate",
            "Amazon CloudWatch",
            "AWS Secrets Manager",
            "Terraform",
            "Health Checks",
            "CloudWatch Alarms"
        ]

        return {
            "application_type": application_type,
            "environment": environment,
            "compute": "Amazon ECS Fargate",
            "container_registry": "Amazon ECR",
            "monitoring": "Amazon CloudWatch",
            "infrastructure_as_code": "Terraform",
            "resources": production_resources,
            "security": [
                "Least Privilege",
                "AWS Secrets Manager",
                "Encrypted configuration"
            ],
            "recommendation": (
                "Use a production-ready ECS Fargate deployment "
                "with health checks, centralized logging, "
                "CloudWatch monitoring, alarms, secure secret "
                "management, and Terraform-managed infrastructure."
            )
        }

    return {
        "application_type": application_type,
        "environment": environment,
        "compute": "Amazon ECS Fargate",
        "container_registry": "Amazon ECR",
        "monitoring": "Amazon CloudWatch",
        "infrastructure_as_code": "Terraform",
        "resources": base_resources,
        "security": [
            "Least Privilege",
            "AWS Secrets Manager"
        ],
        "recommendation": (
            "Use a standard ECS Fargate deployment "
            "managed with Terraform."
        )
    }


# ==========================================================
# SMART INTENT DETECTION
# ==========================================================

def detect_intents(user_request):

    request = user_request.lower()

    intents = []

    # ------------------------------------------------------
    # Deployment
    # ------------------------------------------------------

    deployment_detected = False

    for keyword in DEPLOYMENT_KEYWORDS:

        if keyword in request:

            deployment_detected = True
            break

    if deployment_detected:

        intents.append("deployment")

    # ------------------------------------------------------
    # Security
    # ------------------------------------------------------

    security_detected = False

    for keyword in SECURITY_KEYWORDS:

        if keyword in request:

            security_detected = True
            break

    if security_detected:

        intents.append("security")

    # ------------------------------------------------------
    # Monitoring
    # ------------------------------------------------------

    monitoring_detected = False

    for keyword in MONITORING_KEYWORDS:

        if keyword in request:

            monitoring_detected = True
            break

    if monitoring_detected:

        intents.append("monitoring")

    # ------------------------------------------------------
    # Infrastructure
    # ------------------------------------------------------

    infrastructure_detected = False

    for keyword in INFRASTRUCTURE_KEYWORDS:

        if keyword in request:

            infrastructure_detected = True
            break

    if infrastructure_detected:

        intents.append("infrastructure")

    # ------------------------------------------------------
    # IMPORTANT DECISION LOGIC
    # ------------------------------------------------------
    #
    # Environment words such as:
    #
    # production
    # staging
    # testing
    # development
    #
    # DO NOT automatically mean deployment.
    #
    # Deployment must be explicitly requested.
    #
    # ------------------------------------------------------

    if not intents:

        return ["unknown"]

    return intents


# ==========================================================
# SINGLE INTENT
# ==========================================================

def detect_intent(user_request):

    intents = detect_intents(user_request)

    return intents[0]


# ==========================================================
# CREATE PLAN
# ==========================================================

def create_plan(user_request):

    intents = detect_intents(user_request)

    primary_intent = intents[0]

    application_type = detect_application_type(
        user_request
    )

    environment = detect_environment(
        user_request
    )

    security_validation = validate_security(
        user_request,
        environment
    )

    monitoring_recommendation = (
        get_monitoring_recommendation(
            application_type,
            environment
        )
    )

    infrastructure = (
        get_infrastructure_recommendation(
            application_type,
            environment
        )
    )

    plan = {

        "request": user_request,

        "capability": primary_intent,

        "capabilities": intents,

        "application_type":
            application_type,

        "environment":
            environment,

        "security_validation":
            security_validation,

        "monitoring_recommendation":
            monitoring_recommendation,

        "infrastructure":
            infrastructure,

        "steps": []
    }

    # ======================================================
    # DEPLOYMENT
    # ======================================================

    if "deployment" in intents:

        standards = get_platform_standards()

        plan["steps"].append({
            "action": "Read Platform Standards",
            "result": standards
        })

        architecture = recommend_architecture(
            application_type
        )

        plan["steps"].append({
            "action": "Recommend Architecture",
            "result": architecture
        })

        terraform_plan = generate_terraform_plan(
            application_type
        )

        plan["steps"].append({
            "action": "Generate Terraform Plan",
            "result": terraform_plan
        })

        terraform_template = get_terraform_template()

        plan["steps"].append({
            "action": "Load Terraform Template",
            "result": terraform_template
        })

    # ======================================================
    # SECURITY
    # ======================================================

    if "security" in intents:

        standards = get_platform_standards()

        security = standards["security"]

        plan["steps"].append({
            "action": "Read Security Standards",
            "result": security
        })

        plan["steps"].append({
            "action": "Validate Security",
            "result": security_validation
        })

    # ======================================================
    # MONITORING
    # ======================================================

    if "monitoring" in intents:

        plan["steps"].append({
            "action": "Analyze Monitoring Requirements",
            "result":
                monitoring_recommendation
        })

    # ======================================================
    # INFRASTRUCTURE
    # ======================================================

    if "infrastructure" in intents:

        standards = get_platform_standards()

        terraform = standards["terraform"]

        plan["steps"].append({
            "action": "Read Infrastructure Standards",
            "result": terraform
        })

    # ======================================================
    # UNKNOWN
    # ======================================================

    if primary_intent == "unknown":

        plan["message"] = (
            "I couldn't identify the platform engineering "
            "capability. Try asking about deployment, "
            "security, monitoring, or infrastructure."
        )

    return plan