
"""Deterministic platform problem-solving tools.

These rules provide a useful fallback and give Gemini grounded evidence.
They do not make production changes.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List


PROBLEM_PATTERNS = {
    "ecs_task_crash": [
        "ecs task", "task stopped", "task keeps stopping", "container exited",
        "exit code", "crashloop", "container crash"
    ],
    "high_cpu": [
        "high cpu", "cpu spike", "cpu utilization", "cpu is high"
    ],
    "high_memory": [
        "high memory", "memory spike", "out of memory", "oom", "memory utilization"
    ],
    "high_latency": [
        "high latency", "slow response", "slow api", "latency", "response time"
    ],
    "http_5xx": [
        "500", "502", "503", "504", "5xx", "internal server error",
        "bad gateway", "service unavailable", "gateway timeout"
    ],
    "deployment_failure": [
        "deployment failed", "deploy failed", "deployment failure",
        "release failed", "image pull", "ecr", "rollback"
    ],
    "secret_exposure": [
        "api key", "secret", "password", "credential", "credentials",
        "hardcoded", "leaked secret"
    ],
}


def classify_problem(request: str) -> str:
    text = request.lower()
    for problem_type, patterns in PROBLEM_PATTERNS.items():
        if any(p in text for p in patterns):
            return problem_type
    return "general_platform_problem"


def solve_deterministically(request: str, environment: str) -> Dict[str, Any]:
    text = request.lower()
    problem_type = classify_problem(request)

    common = {
        "problem_type": problem_type,
        "environment": environment,
        "severity": "medium",
        "confidence": "medium",
        "root_causes": [],
        "checks": [],
        "immediate_actions": [],
        "permanent_fix": [],
        "verification": [],
        "rollback": [],
        "risks": [],
    }

    if environment == "production":
        common["severity"] = "high"

    if problem_type == "ecs_task_crash":
        common["root_causes"] = [
            "Application process is exiting or failing its startup check.",
            "Container command/entrypoint or environment configuration is incorrect.",
            "Task health check is failing.",
            "Task has insufficient CPU/memory for startup or workload.",
        ]
        common["checks"] = [
            "Inspect the ECS stopped reason and container exit code.",
            "Review CloudWatch application logs around the first failure.",
            "Verify image tag, command, port, environment variables, and health-check path.",
            "Compare the failed task definition with the last known-good revision.",
        ]
        common["immediate_actions"] = [
            "If customer impact is active, stop rollout and restore the last known-good task definition.",
            "Do not repeatedly restart tasks without checking the stopped reason.",
        ]
        common["permanent_fix"] = [
            "Add startup/health checks and deployment alarms.",
            "Pin tested image versions rather than relying on mutable latest tags.",
            "Add automated smoke tests before production rollout.",
        ]
        common["verification"] = [
            "Confirm new tasks remain healthy across multiple deployment cycles.",
            "Verify error rate and latency return to baseline.",
        ]
        common["rollback"] = [
            "Redeploy the last known-good immutable image/task definition."
        ]

    elif problem_type == "high_cpu":
        common["root_causes"] = [
            "Traffic or concurrency increased.",
            "Application code has CPU-intensive work or a regression.",
            "Insufficient task capacity or inefficient autoscaling thresholds.",
        ]
        common["checks"] = [
            "Compare CPU with request rate, latency, and deployment history.",
            "Check whether CPU increased immediately after a release.",
            "Inspect application-level metrics and slow operations.",
        ]
        common["immediate_actions"] = [
            "If customer impact exists, scale out using the approved autoscaling policy.",
            "Avoid increasing capacity blindly if a recent release correlates with the spike.",
        ]
        common["permanent_fix"] = [
            "Tune autoscaling using CPU plus application demand signals.",
            "Profile the hot path and optimize the expensive operation.",
        ]
        common["verification"] = [
            "Confirm CPU returns to the normal operating range under representative load."
        ]

    elif problem_type == "high_memory":
        common["root_causes"] = [
            "Memory leak or unbounded in-memory data.",
            "Task memory limit is too low for the workload.",
            "Unexpected traffic or large payloads.",
        ]
        common["checks"] = [
            "Compare memory growth over time and across task restarts.",
            "Inspect application heap/process metrics.",
            "Review recent code and configuration changes.",
        ]
        common["immediate_actions"] = [
            "If tasks are approaching OOM, scale out or increase task memory according to the approved capacity policy.",
        ]
        common["permanent_fix"] = [
            "Find and fix the leak or bound memory usage.",
            "Set memory alarms below the hard task limit."
        ]
        common["verification"] = [
            "Run a representative workload and verify memory remains stable."
        ]

    elif problem_type == "high_latency":
        common["root_causes"] = [
            "Downstream dependency latency.",
            "Database or external API saturation.",
            "CPU/memory pressure or inefficient application code.",
        ]
        common["checks"] = [
            "Compare p50/p95/p99 latency with CPU, memory, error rate, and traffic.",
            "Trace or measure downstream dependency latency.",
            "Check whether the problem began after a deployment."
        ]
        common["immediate_actions"] = [
            "Protect overloaded dependencies with timeouts and bounded retries.",
            "If a release caused the regression, use the approved rollback procedure."
        ]
        common["permanent_fix"] = [
            "Set explicit timeouts, retry budgets, and circuit-breaking where appropriate.",
            "Optimize the slow dependency or application path."
        ]
        common["verification"] = [
            "Verify p95/p99 latency against the service SLO."
        ]

    elif problem_type == "http_5xx":
        common["root_causes"] = [
            "Application exception or failed dependency.",
            "Load balancer target health or routing problem.",
            "Deployment/configuration regression.",
        ]
        common["checks"] = [
            "Correlate 5xx timestamps with application logs and deployment events.",
            "Check target health and service availability.",
            "Inspect downstream dependency errors."
        ]
        common["immediate_actions"] = [
            "If the error spike is release-related, pause the rollout and use the approved rollback.",
        ]
        common["permanent_fix"] = [
            "Add error-rate alarms and deployment health gates.",
            "Add automated integration/smoke tests for critical endpoints."
        ]
        common["verification"] = [
            "Confirm 5xx rate is back within the agreed SLO."
        ]

    elif problem_type == "deployment_failure":
        common["root_causes"] = [
            "Container image is unavailable or invalid.",
            "Task definition, IAM, networking, or health check is incorrect.",
            "New revision is incompatible with the runtime."
        ]
        common["checks"] = [
            "Verify the image exists in ECR and the task execution role can pull it.",
            "Inspect ECS service events and stopped task reasons.",
            "Compare the new revision with the last known-good revision."
        ]
        common["immediate_actions"] = [
            "Pause the rollout if production health is degrading.",
            "Use an immutable last-known-good image for rollback."
        ]
        common["permanent_fix"] = [
            "Add CI validation, image scanning, infrastructure validation, and deployment smoke tests."
        ]
        common["verification"] = [
            "Confirm desired task count, target health, logs, and application checks."
        ]

    elif problem_type == "secret_exposure":
        common["severity"] = "critical" if environment == "production" else "high"
        common["root_causes"] = [
            "Secret may have been placed in source code, logs, configuration, or a public repository."
        ]
        common["checks"] = [
            "Determine exactly where the secret was exposed and who could access it.",
            "Check repository history, logs, CI/CD variables, and deployment configuration."
        ]
        common["immediate_actions"] = [
            "Treat an exposed credential as compromised and rotate/revoke it through the approved security process.",
            "Remove the secret from the application source/configuration."
        ]
        common["permanent_fix"] = [
            "Store secrets in AWS Secrets Manager and inject them at runtime.",
            "Add secret scanning to CI/CD and repository protection rules."
        ]
        common["verification"] = [
            "Confirm the old credential no longer works and the new secret is retrieved securely."
        ]

    else:
        common["root_causes"] = [
            "Insufficient evidence to identify a single root cause."
        ]
        common["checks"] = [
            "Provide the environment, symptom, timestamp, recent deployment/change, relevant error message, and key metrics.",
            "Correlate logs, metrics, traces, and deployment events before changing production."
        ]
        common["immediate_actions"] = [
            "Do not make an unverified production change based only on a symptom."
        ]
        common["permanent_fix"] = [
            "Add a runbook and observable SLOs for the recurring issue."
        ]
        common["verification"] = [
            "Define a measurable success condition before closing the incident."
        ]

    if "rollback" not in text and problem_type in {"deployment_failure", "http_5xx", "high_latency"}:
        common["rollback"].append(
            "Use the team's approved rollback mechanism only after confirming the release is the likely cause."
        )

    return common
