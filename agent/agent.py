
from __future__ import annotations

from typing import Any, Dict

from agent.gemini_client import GeminiService
from agent.planner import create_plan
from agent.problem_solver import solve_deterministically


class PlatformEngineeringAgent:
    """Hybrid deterministic + Gemini platform engineering agent.

    Deterministic tools enforce the known platform standards and provide
    incident-solving evidence. Gemini turns that evidence into a clearer,
    contextual problem-solving answer.
    """

    def __init__(self, gemini: GeminiService | None = None):
        self.agent_name = "Platform Engineering Agent"
        self.version = "2.0"
        self.gemini = gemini or GeminiService()

    def process_request(self, user_request: str, mode: str = "architecture") -> Dict[str, Any]:
        request = (user_request or "").strip()

        if not request:
            raise ValueError("Request cannot be empty.")

        if len(request) > 12000:
            raise ValueError("Request is too long. Keep it below 12,000 characters.")

        plan = create_plan(request)
        environment = plan.get("environment", "development")

        trace = [
            "✓ Request received",
            f"✓ Application identified: {plan.get('application_type', 'unknown').capitalize()}",
            f"✓ Environment identified: {environment.capitalize()}",
        ]

        for step in plan.get("steps", []):
            action = step.get("action", "")
            mapping = {
                "Read Platform Standards": "✓ Platform standards retrieved",
                "Recommend Architecture": "✓ Architecture recommended",
                "Generate Terraform Plan": "✓ Terraform plan generated",
                "Load Terraform Template": "✓ Terraform template loaded",
                "Read Security Standards": "✓ Security standards retrieved",
                "Validate Security": "✓ Security validation completed",
                "Analyze Monitoring Requirements": "✓ Monitoring requirements analyzed",
                "Read Infrastructure Standards": "✓ Infrastructure standards retrieved",
            }
            if action in mapping:
                trace.append(mapping[action])

        problem = solve_deterministically(request, environment)
        trace.append(f"✓ Problem classification: {problem['problem_type']}")

        if problem["problem_type"] != "general_platform_problem":
            trace.append("✓ Deterministic troubleshooting runbook generated")

        trusted_context = {
            "platform_standards": plan.get("steps", []),
            "security_validation": plan.get("security_validation", {}),
            "monitoring": plan.get("monitoring_recommendation", {}),
            "infrastructure": plan.get("infrastructure", {}),
            "problem_solver_evidence": problem,
        }

        gemini_result = self.gemini.solve(
            request,
            trusted_context,
            mode=mode,
        )

        if gemini_result.get("answer"):
            answer = gemini_result["answer"]
            trace.append(f"✓ Gemini reasoning completed ({self.gemini.model})")
            source = "Gemini + deterministic platform tools"
        else:
            answer = self._fallback_answer(plan, problem)
            source = "Deterministic platform tools"
            trace.append("✓ Deterministic fallback response generated")

        trace.append("✓ Final recommendation created")

        return {
            "trace": trace,
            "response": self._format_answer(answer),
            "structured_answer": answer,
            "source": source,
            "gemini_enabled": self.gemini.enabled,
            "model": self.gemini.model,
            "capabilities": plan.get("capabilities", []),
            "application_type": plan.get("application_type", "unknown"),
            "environment": environment,
            "security_validation": plan.get("security_validation", {}),
            "monitoring_recommendation": plan.get("monitoring_recommendation", {}),
            "infrastructure": plan.get("infrastructure", {}),
            "problem": problem,
            "plan": plan,
        }

    @staticmethod
    def _fallback_answer(plan: Dict[str, Any], problem: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "summary": (
                plan.get("message")
                or problem.get("root_causes", ["Use the checks below."])[0]
            ),
            "problem_type": problem["problem_type"],
            "severity": problem["severity"],
            "confidence": problem["confidence"],
            "root_causes": problem["root_causes"],
            "checks": problem["checks"],
            "immediate_actions": problem["immediate_actions"],
            "permanent_fix": problem["permanent_fix"],
            "verification": problem["verification"],
            "rollback": problem["rollback"],
            "risks": problem["risks"],
        }

    @staticmethod
    def _format_answer(answer: Dict[str, Any]) -> str:
        lines = [
            "### 🤖 AI Platform Engineering Analysis",
            "",
            answer.get("summary", "No summary available."),
            "",
            f"**Problem type:** {answer.get('problem_type', 'unknown')}",
            f"**Severity:** {answer.get('severity', 'unknown')}",
            f"**Confidence:** {answer.get('confidence', 'unknown')}",
        ]

        sections = [
            ("🔎 Likely Root Causes", "root_causes"),
            ("🧪 Checks / Evidence", "checks"),
            ("🚑 Immediate Safe Actions", "immediate_actions"),
            ("🛠️ Permanent Fix", "permanent_fix"),
            ("✅ Verification", "verification"),
            ("↩️ Rollback / Contingency", "rollback"),
            ("⚠️ Risks", "risks"),
        ]

        for title, key in sections:
            values = answer.get(key, [])
            if values:
                lines.extend(["", f"**{title}**"])
                lines.extend([f"- {v}" for v in values])

        return "\n".join(lines)


agent = PlatformEngineeringAgent()
