# 🤖 Platform Engineering AI Agent

A production-oriented Platform Engineering assistant built with **Streamlit + Google Gemini + deterministic engineering tools**.

## Purpose

It turns developer requests and production symptoms into standardized, explainable platform recommendations.

```text
Request → Intent/Environment → Deterministic Rules → Problem Solver
        → Trusted Context → Gemini Reasoning → Solution + Verification/Rollback
```

## Problem solving

Try:
- `My production ECS tasks keep stopping after the latest deployment.`
- `Production API latency and 5xx errors increased after a release.`
- `CPU is constantly above 85% in ECS production.`
- `We accidentally exposed an API key in source code.`
- `Deploy a Python API to production securely with ECS Fargate and Terraform.`

The deterministic solver gives grounded evidence and safe checks. Gemini contextualizes the result.

## Gemini setup

Google's current recommended Python SDK is `google-genai`.

```bash
pip install -r requirements.txt
```

Set `GEMINI_API_KEY` as an environment variable, or add it to Streamlit Community Cloud Secrets. Never commit the key.

Run:

```bash
streamlit run app.py
```

## Why it is an agent

It interprets an objective, creates a plan, calls deterministic tools, classifies problems, gathers trusted context, reasons with an LLM, and produces verification/rollback guidance.

It is currently an **advisory/read agent**. It deliberately does not run AWS, Terraform, Docker or production deployment commands.

## Production hardening roadmap

For real internal production use, add SSO/OIDC, RBAC, centralized audit logs, internal-document retrieval, secret/dependency scanning, centralized rate limits, prompt-injection defenses, model evaluation tests, least-privilege AWS roles, agent telemetry/cost tracking, and human approval for any future write/action tools.
