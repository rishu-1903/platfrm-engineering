import json
import os


# ==========================================================
# 1. Get Platform Standards
# ==========================================================

def get_platform_standards():
    """
    Reads the platform engineering standards
    from the local knowledge base.
    """

    base_dir = os.path.dirname(os.path.dirname(__file__))

    file_path = os.path.join(
        base_dir,
        "knowledge",
        "platform_standards.json"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        standards = json.load(file)

    return standards


# ==========================================================
# 2. Recommend Architecture
# ==========================================================

def recommend_architecture(application_type):
    """
    Recommends an architecture based on
    the application type.
    """

    standards = get_platform_standards()

    if application_type.lower() == "python":

        return {
            "application": "Python Application",
            "framework": standards["python"]["frameworks"][0],
            "container": standards["python"]["containerization"],
            "registry": standards["aws"]["container_registry"],
            "compute": standards["aws"]["compute"],
            "monitoring": standards["aws"]["monitoring"]
        }

    return {
        "message": "Architecture not available for this application type."
    }


# ==========================================================
# 3. Generate Terraform Plan
# ==========================================================

def generate_terraform_plan(application_type):
    """
    Generates a Terraform deployment plan.
    """

    standards = get_platform_standards()

    if application_type.lower() == "python":

        return {
            "terraform": "Required",
            "provider": standards["terraform"]["provider"],
            "resources": [
                "ECR Repository",
                "ECS Cluster",
                "ECS Service",
                "CloudWatch Logs"
            ],
            "deployment_flow":
                "Python → Docker → ECR → ECS → CloudWatch"
        }

    return {
        "message": "Terraform plan not available."
    }


# ==========================================================
# 4. Read Terraform Template
# ==========================================================

def get_terraform_template():
    """
    Reads the local Terraform ECS template.
    """

    base_dir = os.path.dirname(os.path.dirname(__file__))

    file_path = os.path.join(
        base_dir,
        "templates",
        "terraform_ecs.tf"
    )

    with open(file_path, "r", encoding="utf-8") as file:
        template = file.read()

    return template