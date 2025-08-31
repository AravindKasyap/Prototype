# streamlit_app.py
# Strategic Workforce Planning – AI-assisted HR Prototype
# Author: ChatGPT (GPT-5 Thinking)
# Notes: This is a self‑contained prototype. No external APIs required.

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

# ---------------------------
# Page / Theme Setup
# ---------------------------
st.set_page_config(
    page_title="Strategic Workforce Planning – HR",
    page_icon="🤖",
    layout="wide",
    menu_items={
        "Report a bug": None,
        "About": "Prototype Streamlit app for Strategic Workforce Planning using AI/ML and workflow automations.",
    },
)

# Minimal CSS polish
st.markdown(
    """
    <style>
    .small-muted{font-size:0.86rem; color:#6b7280}
    .pill{display:inline-block;padding:4px 10px;border-radius:999px;font-size:0.8rem;margin-right:6px}
    .pill-ok{background:#ECFDF5;color:#065F46;border:1px solid #A7F3D0}
    .pill-warn{background:#FFF7ED;color:#9A3412;border:1px solid #FED7AA}
    .pill-bad{background:#FEF2F2;color:#991B1B;border:1px solid #FECACA}
    .kpi-card{background:#ffffff;border:1px solid #e5e7eb;border-radius:16px;padding:16px}
    .section{border:1px solid #e5e7eb;border-radius:16px;padding:18px;background:#fff}
    .hdr{font-weight:700;margin-bottom:8px}
    .sub{color:#6b7280}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------
# Sample Data Generators
# ---------------------------

def seed_rng(seed: int = 42):
    random.seed(seed)
    np.random.seed(seed)

seed_rng(123)

DEPARTMENTS = [
    "Retail Banking",
    "Corporate Banking",
    "Risk & Compliance",
    "Technology",
    "Operations",
    "HR",
    "Finance",
    "Marketing",
]

LOCATIONS = ["Mumbai", "Bengaluru", "Chennai", "Hyderabad", "Delhi", "Pune", "Kolkata"]

def make_attrition_df() -> pd.DataFrame:
    rows = []
    for d in DEPARTMENTS:
        headcount = np.random.randint(60, 320)
        monthly_attrition_rate = np.round(np.random.uniform(0.8, 3.5), 2) # % per month
        predicted_leavers = int(np.round(headcount * monthly_attrition_rate / 100.0))
        backfill_pipeline = np.random.randint(0, max(1, predicted_leavers + 2))
        rows.append({
            "Department": d,
            "Headcount": headcount,
            "Predicted Attrition % (30d)": monthly_attrition_rate,
            "Predicted Leavers (30d)": predicted_leavers,
            "Candidates in Pipeline": backfill_pipeline,
        })
    return pd.DataFrame(rows)


def make_budget_df() -> pd.DataFrame:
    rows = []
    for d in DEPARTMENTS:
        annual_budget = np.random.randint(50, 300)  # hiring budget (number of positions)
        approved = np.random.randint(int(annual_budget*0.5), annual_budget)
        utilized = np.random.randint(0, approved)
        pending = approved - utilized
        rows.append({
            "Department": d,
            "Annual Hiring Budget (positions)": annual_budget,
            "Approved (positions)": approved,
            "Utilized (positions)": utilized,
            "Pending (positions)": pending,
        })
    return pd.DataFrame(rows)


def make_resignations_df() -> pd.DataFrame:
    n = np.random.randint(25, 80)
    data = {
        "EmpID": [f"E{1000+i}" for i in range(n)],
        "Department": np.random.choice(DEPARTMENTS, n),
        "Location": np.random.choice(LOCATIONS, n),
        "Resignation Date": [datetime.today().date() - timedelta(days=np.random.randint(0, 45)) for _ in range(n)],
        "Notice End": [datetime.today().date() + timedelta(days=np.random.randint(5, 60)) for _ in range(n)],
        "Criticality": np.random.choice(["High", "Medium", "Low"], n, p=[0.25, 0.5, 0.25]),
    }
    df = pd.DataFrame(data)
    # Planning numbers derived
    df["Backfill Required"] = np.where(df["Criticality"].isin(["High", "Medium"]), 1, 0)
    return df


def make_ai_workflows_df() -> pd.DataFrame:
    workflows = [
        "Attrition model refresh",
        "Budget sync (ERP → HRIS)",
        "ATS requisition bot",
        "Offer pipeline check",
        "Business expansion watcher",
        "Skill-gap analysis",
        "Diversity hiring monitor",
    ]
    rows = []
    for w in workflows:
        status = np.random.choice(["OK", "Warning", "Error"], p=[0.65, 0.25, 0.10])
        last_run = datetime.now() - timedelta(hours=np.random.randint(1, 72))
        next_run = datetime.now() + timedelta(hours=np.random.randint(1, 24))
        rows.append({
            "Workflow": w,
            "Status": status,
            "Last Run": last_run.strftime("%Y-%m-%d %H:%M"),
            "Next Run": next_run.strftime("%Y-%m-%d %H:%M"),
        })
    return pd.DataFrame(rows)

# Cache data per session; allow refresh via button
@st.cache_data(show_spinner=False)
def generate_all_data(seed_val: int):
    seed_rng(seed_val)
    return {
        "attrition": make_attrition_df(),
        "budget": make_budget_df(),
        "resignations": make_resignations_df(),
        "workflows": make_ai_workflows_df(),
    }

if "seed" not in st.session_state:
    st.session_state.seed = 123

# Sidebar Menu
st.sidebar.title("📋 Menu")
page = st.sidebar.radio(
    "Navigate",
    ["Dashboard", "Solution", "Tech stack", "Cost–Benefit Analysis","RAG"],
    index=0,
)

st.sidebar.markdown("---")
if st.sidebar.button("🔄 Regenerate Sample Data"):
    st.session_state.seed = np.random.randint(1, 1000000)

data = generate_all_data(st.session_state.seed)
attr_df = data["attrition"]
budg_df = data["budget"]
resg_df = data["resignations"]
flow_df = data["workflows"]

# Convenience maps for status pills
STATUS_TO_CLASS = {"OK": "pill-ok", "Warning": "pill-warn", "Error": "pill-bad"}

# ---------------------------
# Header
# ---------------------------
st.title("Strategic Workforce Planning – HR")

# ---------------------------
# Dashboard Page
# ---------------------------
if page == "Dashboard":
    st.subheader("📊 Executive Dashboard")

    # KPI Row
    total_headcount = int(attr_df["Headcount"].sum())
    total_predicted = int(attr_df["Predicted Leavers (30d)"].sum())
    avg_attrition = np.round(attr_df["Predicted Attrition % (30d)"].mean(), 2)
    open_budget = int(budg_df["Pending (positions)"].sum())
    planned_backfills = int(resg_df["Backfill Required"].sum())

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.metric("Total Headcount", f"{total_headcount:,}")
    with c2:
        st.metric("Predicted Leavers (30 days)", f"{total_predicted:,}", delta=f"{avg_attrition}% avg")
    with c3:
        st.metric("Open Budget (positions)", f"{open_budget:,}")
    with c4:
        st.metric("Planned Backfills", f"{planned_backfills:,}")
    with c5:
        ok_rate = (flow_df["Status"].eq("OK").mean() * 100).round(1)
        st.metric("AI Workflows Healthy", f"{ok_rate}%")

    st.markdown("")

    # Charts
    ch1, ch2 = st.columns((1,1))
    with ch1:
        st.markdown("### Attrition by Department (30d forecast)")
        chart_df = attr_df.set_index("Department")["Predicted Leavers (30d)"]
        st.bar_chart(chart_df)
    with ch2:
        st.markdown("### Budget Utilization vs Pending (positions)")
        bud_chart = budg_df.set_index("Department")[
            ["Utilized (positions)", "Pending (positions)"]
        ]
        st.bar_chart(bud_chart)

    st.markdown("")

  

    st.markdown("### Resignation Planning (last 45 days)")
    st.dataframe(resg_df.sort_values("Notice End"), use_container_width=True)

# ---------------------------
# Solution Page
# ---------------------------
elif page == "Solution":
    st.subheader("🧭 Solution – AI Workflows & Orchestration")

    st.markdown(
        """
        **Objective:** Automate strategic workforce planning by predicting attrition, aligning to budgets, and creating ATS requisitions via AI agents and event‑driven workflows.
        
        **Key Automations (prototype):**
        - **Attrition Prediction** → Quaterly model refresh; outputs by department and criticality.
        - **Budget Verification** → cross‑checks approved headcount vs. current openings.
        - **ATS Requisition Creation** → agent creates/updates requisitions with SLAs and tags.
        - **Pipeline Check** → reuse existing candidates before creating new reqs.
        - **Business Expansion Watcher** → listens to new business units/locations and recommends net-new roles.
        - **SLA & Status Reporting** → centralized monitor for workflow health and exceptions.
        """
    )

    # Simulated real-time workflow feed
    st.markdown("#### Live Workflow Feed (simulated)")
    steps = [
        ("Attrition model refresh", "Completed", "OK"),
        ("Pull approved budgets", "Completed", "OK"),
        ("Cross-check budget vs vacancies", "Completed", "OK"),
        ("Identify impacted departments", "Completed", "OK"),
        ("Look for existing candidate pipelines", "Completed", "OK"),
        ("Create/Update ATS requisitions", "In Progress", "Warning"),
        ("Notify TA + Hiring Managers", "Queued", "OK"),
    ]

    feed = pd.DataFrame(steps, columns=["Workflow Step", "Status", "Health"])
    st.dataframe(feed, hide_index=True, use_container_width=True)

    st.markdown("#### Department-wise Actions (derived from predictions & budgets)")
    action_rows = []
    for _, row in attr_df.iterrows():
        dept = row["Department"]
        need = int(row["Predicted Leavers (30d)"])
        pending_budget = int(budg_df.loc[budg_df["Department"]==dept, "Pending (positions)"].values[0])
        in_pipeline = int(row["Candidates in Pipeline"])
        to_create = max(0, need - in_pipeline)
        if to_create > pending_budget:
            create_status = "Hold (Budget Shortfall)"
        elif to_create == 0:
            create_status = "Reuse pipeline"
        else:
            create_status = f"Create {to_create} req(s)"
        action_rows.append({
            "Department": dept,
            "Predicted Leavers (30d)": need,
            "Candidates in Pipeline": in_pipeline,
            "Pending Budget (positions)": pending_budget,
            "Action": create_status,
            "ETA to Fill (days)": np.random.randint(15, 45)
        })
    st.dataframe(pd.DataFrame(action_rows), use_container_width=True, hide_index=True)

    st.markdown("#### Exception Queue")
    exceptions = pd.DataFrame([
        {"Type": "Budget Mismatch", "Department": "Technology", "Detail": "ERP shows 10 approved; HRIS shows 8.", "Owner": "HR Ops", "ETA": "2 days"},
        {"Type": "ATS API Error", "Department": "Operations", "Detail": "429 rate limit hit while creating reqs.", "Owner": "DevOps", "ETA": "4 hours"},
        {"Type": "Data Quality", "Department": "Marketing", "Detail": "Missing cost center for BU East.", "Owner": "Finance Ops", "ETA": "1 day"},
    ])
    st.dataframe(exceptions, use_container_width=True, hide_index=True)

    with st.expander("Proposed Event-driven Architecture (textual)"):
        st.markdown(
            """
            - **EventBridge** routes events: `attrition.predicted`, `budget.approved`, `org.expansion.created`, `ats.requisition.created`.
            - **Step Functions** orchestrate: *Predict → Verify Budget → Check Pipeline → Create/Update Reqs → Notify*.
            - **Lambda**/ECS tasks implement agents for system-specific actions.
            - **S3/Glue/Athena** serve features and logs; **SageMaker** hosts/refreshes ML models; **Bedrock** hosts LLM agents.
            - **Secrets Manager / IAM / KMS** for secure credentials and encryption; **CloudWatch** for metrics & alerts.
            - **QuickSight** (optional) for BI dashboards.
            """
        )
        
# ---------------------------
# RAG Chatbot Page
# ---------------------------
elif page == "RAG":
    st.subheader("💬 RAG-style Chatbot (Simulated)")

    st.caption("Ask natural questions about attrition, budgets, requisitions, etc. The assistant retrieves numbers from dashboards and simulates reasoning flow.")

    if "rag_history" not in st.session_state:
        st.session_state.rag_history = []

    # Chat input
    user_query = st.chat_input("Ask me something about workforce planning...")

    if user_query:
        # Save user msg
        st.session_state.rag_history.append({"role": "user", "content": user_query})

        # Basic intent recognition
        query = user_query.lower()
        flow = []
        result = ""

        if "attrition" in query:
            flow.append("1. Identify departments mentioned (or use all if none).")
            flow.append("2. Retrieve predicted attrition numbers from attrition dataset.")
            if any(d.lower() in query for d in DEPARTMENTS):
                dept = [d for d in DEPARTMENTS if d.lower() in query][0]
                val = int(attr_df.loc[attr_df["Department"]==dept, "Predicted Leavers (30d)"].values[0])
                result = f"Predicted leavers in **{dept}** (next 30d): {val}"
            else:
                total = int(attr_df["Predicted Leavers (30d)"].sum())
                result = f"Total predicted attrition across all departments (30d): {total}"

        elif "budget" in query:
            flow.append("1. Match department(s) if given.")
            flow.append("2. Retrieve approved and pending budget positions.")
            if any(d.lower() in query for d in DEPARTMENTS):
                dept = [d for d in DEPARTMENTS if d.lower() in query][0]
                row = budg_df.loc[budg_df["Department"]==dept]
                approved = int(row["Approved (positions)"].values[0])
                pending = int(row["Pending (positions)"].values[0])
                result = f"**{dept}** → Approved: {approved}, Pending: {pending}"
            else:
                total_pending = int(budg_df["Pending (positions)"].sum())
                result = f"Total pending budget positions across depts: {total_pending}"

        elif "req" in query or "requisition" in query:
            flow.append("1. Use attrition predictions minus pipeline candidates.")
            flow.append("2. Compare with pending budget to decide req creation.")
            actions = []
            for _, row in attr_df.iterrows():
                dept = row["Department"]
                need = int(row["Predicted Leavers (30d)"])
                pipeline = int(row["Candidates in Pipeline"])
                pending = int(budg_df.loc[budg_df["Department"]==dept, "Pending (positions)"].values[0])
                to_create = max(0, need - pipeline)
                if to_create > 0 and pending > 0:
                    actions.append(f"{dept}: Create {min(to_create, pending)} req(s)")
            result = "Requisition plan:\n" + "\n".join(actions) if actions else "No new requisitions needed."

        else:
            flow.append("1. Could not detect specific intent (attrition/budget/reqs).")
            result = "I can answer about attrition, budgets, requisitions. Try asking: *Attrition in Technology*."

        # Append response
        st.session_state.rag_history.append({
            "role": "assistant",
            "content": f"**Steps:**\n- " + "\n- ".join(flow) + f"\n\n**Result:** {result}"
        })

    # Display chat
    for msg in st.session_state.rag_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
        

# ---------------------------
# Tech Stack Page
# ---------------------------
elif page == "Tech stack":
    st.subheader("🧱 Production-grade Tech Stack")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### Data & Storage")
        st.markdown(
            "- **Amazon S3** – data lake for raw/processed HR data, model artifacts.\n"
            "- **Amazon Redshift** (optional) – warehouse for scalable analytics.\n"
        )
        st.markdown("### ML/AI")
        st.markdown(
            "- **Amazon SageMaker** – training, model registry, batch/real-time inference for attrition.\n"          
        )
        
    with col2:
        st.markdown("### Application & UI")
        st.markdown(
            "- **Streamlit** – internal console (this app).\n"
        )
        
        st.markdown("### External Systems (examples)")
        st.markdown(
            "- **ATS**: Phenom (via API connectors).\n"
            "- **HRIS/ERP**: Oracle Fusion, SNOW.\n"
            "- **Identity/Email**: SMTP/Webhooks for alerts."
        )


# ---------------------------
# Cost–Benefit Page
# ---------------------------
elif page == "Cost–Benefit Analysis":
    st.subheader("💰 Cost–Benefit (Lean Prototype → Production)")


    st.markdown("#### Team & Duration ")
    c1, c2, c3 = st.columns(3)
    with c1:
        weeks = st.slider("Duration (weeks)", min_value=3, max_value=12, value=4)
    with c2:
        sprint_hours = st.number_input("Hours per person per week", min_value=20, max_value=50, value=32)
    with c3:
        cloud_monthly = st.number_input("Cloud/Tools (₹/month)", min_value=0, value=30000, step=5000)

    st.markdown("#### Roles & Rates (₹/hour –)")
    roles = [
        {"Role": "Full‑stack App Dev", "Count": 1, "Rate": 1500},
        {"Role": "Data/ML Engineer", "Count": 1, "Rate": 1700},
        {"Role": "Integration Engineer", "Count": 1, "Rate": 1600},
        {"Role": "DevOps (fractional)", "Count": 0.25, "Rate": 1600},
        {"Role": "Project Manager (fractional)", "Count": 0.25, "Rate": 1400},
    ]

    role_df = pd.DataFrame(roles)

    # Compute costs
    role_df["Hours Total"] = role_df["Count"] * sprint_hours * weeks
    role_df["Cost (₹)"] = (role_df["Hours Total"] * role_df["Rate"]).round(0)

    people_cost = int(role_df["Cost (₹)"].sum())
    cloud_cost = int(np.ceil(cloud_monthly * max(1, weeks/4)))

    # Contingency minimal 8%
    contingency = int(round(0.08 * (people_cost + cloud_cost)))
    grand_total = people_cost + cloud_cost + contingency

    st.markdown("#### Cost Table (auto‑calculated)")
    st.dataframe(role_df, hide_index=True, use_container_width=True)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("People Cost (₹)", f"{people_cost:,}")
    m2.metric("Cloud & Tools (₹)", f"{cloud_cost:,}")
    m3.metric("Contingency 8% (₹)", f"{contingency:,}")
    m4.metric("**Minimum Total (₹)**", f"{grand_total:,}")

    st.markdown("#### Scope covered in this estimate")
    st.markdown(
        "- Data integrations (ATS, HR sytems) – read/write connectors.\n"
        "- Attrition model (baseline), inference +  refresh + feedback.\n"
        "- Event-driven orchestration (predictions → budgets → pipeline → ATS reqs).\n"
    )

    st.markdown("#### Aggressive Timeline")
    st.markdown(
        f"- **{weeks} weeks** with lean team above.\n"
        "- Phase 1 (Week 1–2): Data plumbing, feature set, baseline model.\n"
        "- Phase 2 (Week 3): Workflows & ATS automation.\n"
        "- Phase 3 (Week 4): Hardening, auth, dashboards, UAT."
    )

    st.success("This is an intentionally minimal, cost‑efficient plan suitable for an internal pilot.")

# ---------------------------
# Footer
# ---------------------------
st.markdown("---")
st.caption("Prototype only. Replace sample data with secure connectors and real models for production use.")
