import os
import time
import streamlit as st  # type: ignore[reportMissingImports]
from agent.agent import agent

st.set_page_config(page_title="Platform Engineering AI Agent", page_icon="🤖", layout="wide")
st.title("🤖 Platform Engineering AI Agent")
st.caption("Gemini-powered internal developer platform assistant")

try:
    key = st.secrets.get("GEMINI_API_KEY", "")
except Exception:
    key = ""
if key and not os.getenv("GEMINI_API_KEY"):
    os.environ["GEMINI_API_KEY"] = key

if agent.gemini.enabled:
    st.success(f"Gemini enabled • {agent.gemini.model}")
else:
    st.info("Gemini is not configured. Running deterministic fallback mode.")

with st.sidebar:
    st.header("🛠️ Capabilities")
    st.markdown("""**🚀 Architecture & Deployment**  
AWS ECS/Fargate, ECR, Docker, Terraform

**🔐 Security**  
Secrets, IAM, least privilege

**📊 Observability**  
Logs, metrics, health checks, alerts

**🧩 Problem Solving**  
ECS failures, CPU/memory, latency, 5xx, deployments, secrets

**🧠 Gemini Reasoning**  
Grounded in local platform standards""")
    st.divider()
    st.caption("v2.0 • Advisory only — no production changes are executed")

mode = st.radio("What do you want the agent to do?", ["Architecture / Design", "Production Problem Solver"], horizontal=True)
request_mode = "problem" if mode == "Production Problem Solver" else "architecture"

if request_mode == "problem":
    st.subheader("🧩 Describe the production problem")
    st.caption("Include environment, symptom, timestamp, recent changes, errors and metrics if available.")
    placeholder = "Example: Production ECS service started returning 503s after today's deployment."
else:
    st.subheader("🏗️ Describe your platform requirement")
    placeholder = "Example: Deploy my FastAPI application to AWS production with ECS Fargate, secure secrets, health checks, monitoring and Terraform."

cols = st.columns(3)
examples = [
    ("🚀 Deployment", "Deploy a Python API to production securely with ECS Fargate and Terraform."),
    ("🧩 ECS Incident", "My production ECS tasks keep stopping after the latest deployment."),
    ("🚨 API Incident", "Production API latency and 5xx errors increased after a release."),
]
for i, (label, text) in enumerate(examples):
    if cols[i].button(label, use_container_width=True):
        st.session_state["request"] = text

request = st.text_area("Request", value=st.session_state.get("request", ""), placeholder=placeholder, height=150)
analyze = st.button("🚀 Analyze & Solve", type="primary", use_container_width=True)

if analyze:
    if not request.strip():
        st.warning("Please enter a request.")
    elif time.time() - st.session_state.get("last_request_time", 0) < 2:
        st.warning("Please wait a moment before sending another request.")
    else:
        st.session_state["last_request_time"] = time.time()
        with st.spinner("🤖 Agent is planning, checking rules, and solving..."):
            try:
                result = agent.process_request(request, mode=request_mode)
                st.success("Analysis completed")
                c1,c2,c3,c4 = st.columns(4)
                c1.metric("Application", result["application_type"].capitalize())
                c2.metric("Environment", result["environment"].capitalize())
                c3.metric("Problem", result["problem"]["problem_type"])
                c4.metric("AI", "Gemini" if result["gemini_enabled"] else "Fallback")

                st.subheader("🤖 Agent Execution")
                for item in result["trace"]: st.write(item)

                st.subheader("🧠 Solution")
                st.markdown(result["response"])

                with st.expander("🔐 Security Validation"):
                    sec=result["security_validation"]
                    st.write(f"Status: **{sec.get('status','UNKNOWN')}**")
                    for x in sec.get("issues",[]): st.warning(x)
                    for x in sec.get("recommendations",[]): st.write(f"• {x}")

                with st.expander("📊 Monitoring Recommendation"):
                    mon=result["monitoring_recommendation"]
                    st.write(f"Service: **{mon.get('service','N/A')}**")
                    st.write("Metrics:")
                    for x in mon.get("recommended_metrics",[]): st.write(f"• {x}")
                    st.write("Alerts:")
                    for x in mon.get("alerts",[]): st.write(f"• {x}")

                with st.expander("🏗️ Infrastructure Recommendation"): st.json(result["infrastructure"])
                with st.expander("🧾 Grounded Problem-Solving Evidence"): st.json(result["problem"])
                with st.expander("📋 Execution Plan"): st.json(result["plan"])
            except Exception as exc:
                st.error("The request could not be processed.")
                st.exception(exc)

st.divider()
st.caption("Production-oriented: deterministic guardrails + grounded Gemini reasoning. No infrastructure changes are executed automatically.")
