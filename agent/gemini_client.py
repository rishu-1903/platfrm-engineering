
"""Gemini integration for the Platform Engineering Agent.

Uses Google's current `google-genai` SDK. The API key is read only from
GEMINI_API_KEY / Streamlit secrets; never hard-code credentials.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional

try:
    from google import genai
    from google.genai import types
except ImportError:  # allows deterministic mode to work without the SDK
    genai = None
    types = None


DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")


class GeminiService:
    """Small, testable wrapper around Gemini."""

    def __init__(self, api_key: Optional[str] = None, model: str = DEFAULT_MODEL):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model
        self.client = None

        if self.api_key and genai is not None:
            self.client = genai.Client(api_key=self.api_key)

    @property
    def enabled(self) -> bool:
        return self.client is not None

    def solve(
        self,
        user_request: str,
        trusted_context: Dict[str, Any],
        mode: str = "architecture",
    ) -> Dict[str, Any]:
        """Ask Gemini to reason over trusted platform context.

        The model is advisory. It is deliberately not allowed to execute shell,
        AWS, Terraform, Git, or other side effects from this application.
        """
        if not self.enabled:
            return {
                "enabled": False,
                "answer": None,
                "error": "Gemini is not configured. Set GEMINI_API_KEY.",
            }

        system_instruction = """
You are a senior Platform Engineering / SRE assistant.

Your job is to solve developer platform problems using ONLY the supplied
trusted platform context and the user's request. Do not invent company
standards, cloud resources, outages, credentials, metrics, or facts.

Priorities:
1. Safety and security.
2. Reliability and rollback.
3. Least privilege and secret protection.
4. Observable, testable recommendations.
5. Prefer the platform standards in the supplied context.
6. Never claim that you executed AWS, Terraform, Docker, Kubernetes, Git,
   or any production change. You only recommend and generate plans.

For incident/problem-solving requests, identify:
- likely root causes (ranked)
- evidence or signals to check
- immediate safe mitigation
- permanent fix
- verification steps
- rollback/contingency
- severity and confidence

For architecture requests, identify:
- recommended design
- why it fits
- security controls
- observability
- deployment/rollback strategy
- implementation steps

Return valid JSON with exactly these top-level keys:
summary, problem_type, severity, confidence, root_causes, checks,
immediate_actions, permanent_fix, verification, rollback, risks.

Each list value must be an array of short strings.
"""

        payload = {
            "mode": mode,
            "user_request": user_request[:12000],
            "trusted_platform_context": trusted_context,
        }

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=json.dumps(payload, ensure_ascii=False),
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.2,
                    max_output_tokens=1800,
                    response_mime_type="application/json",
                ),
            )

            raw = (response.text or "").strip()
            data = json.loads(raw)
            return {"enabled": True, "answer": data, "error": None}

        except Exception as exc:
            # Do not expose secrets or raw request headers in the UI.
            return {
                "enabled": True,
                "answer": None,
                "error": f"Gemini request failed: {type(exc).__name__}",
            }
