"""StartupForge AI — Streamlit Dashboard.

Multi-page dashboard for launching crews, viewing results, browsing
history, and analyzing performance.

Start with:
    streamlit run ui/streamlit_app.py
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import streamlit as st

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from features.execution_history import ExecutionHistory
from features.cost_tracker import CostTracker


# ── Page Config ────────────────────────────────────────────────
st.set_page_config(
    page_title="StartupForge AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .stApp {
        font-family: 'Inter', sans-serif;
    }

    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        text-align: center;
    }

    .main-header h1 {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
    }

    .main-header p {
        font-size: 1.1rem;
        opacity: 0.9;
        margin-top: 0.5rem;
    }

    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        border: 1px solid rgba(0,0,0,0.05);
    }

    .metric-card h3 {
        font-size: 2rem;
        font-weight: 700;
        color: #2d3748;
        margin: 0;
    }

    .metric-card p {
        color: #718096;
        font-size: 0.85rem;
        margin: 0;
    }

    .agent-card {
        background: white;
        padding: 1.2rem;
        border-radius: 12px;
        border-left: 4px solid;
        margin-bottom: 0.8rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
    }

    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }

    .status-completed { background: #c6f6d5; color: #22543d; }
    .status-running { background: #bee3f8; color: #2a4365; }
    .status-failed { background: #fed7d7; color: #742a2a; }

    .feature-badge {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        background: linear-gradient(135deg, #667eea, #764ba2);
        color: white;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 0.2rem;
    }
</style>
""", unsafe_allow_html=True)


# ── Sidebar Navigation ────────────────────────────────────────
st.sidebar.markdown("## 🚀 StartupForge AI")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Navigate",
    [
        "🏠 Launch Crew",
        "📊 Results & Analytics",
        "📜 Run History",
        "📥 Export Reports",
        "ℹ️ About",
    ],
    label_visibility="collapsed",
)

# Initialize history
history = ExecutionHistory()


# ── PAGE: Launch Crew ──────────────────────────────────────────
if page == "🏠 Launch Crew":
    st.markdown("""
    <div class="main-header">
        <h1>🚀 StartupForge AI</h1>
        <p>Multi-Agent Startup Strategy Generator</p>
    </div>
    """, unsafe_allow_html=True)

    # Feature badges
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <span class="feature-badge">💰 Cost Tracking</span>
        <span class="feature-badge">📊 Performance Analytics</span>
        <span class="feature-badge">🛡️ Output Guardrails</span>
        <span class="feature-badge">📁 PDF Export</span>
        <span class="feature-badge">🔄 Run History</span>
    </div>
    """, unsafe_allow_html=True)

    # Agent showcase
    st.markdown("### 🤖 Your AI Team")
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("""
        <div class="agent-card" style="border-color: #e53e3e;">
            <strong>👔 CEO Agent</strong><br/>
            <small>Serial entrepreneur • Strategy synthesis • Delegation</small>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="agent-card" style="border-color: #38a169;">
            <strong>💰 Finance Agent</strong><br/>
            <small>Goldman Sachs vet • Financial models • Projections</small>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown("""
        <div class="agent-card" style="border-color: #3182ce;">
            <strong>📣 Marketing Agent</strong><br/>
            <small>Growth expert • GTM strategy • Campaign plans</small>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown("""
        <div class="agent-card" style="border-color: #805ad5;">
            <strong>💻 Developer Agent</strong><br/>
            <small>Seasoned CTO • Architecture • MVP roadmap</small>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Input form
    st.markdown("### 📝 Enter Your Startup Idea")

    startup_idea = st.text_area(
        "Describe your startup idea in detail",
        placeholder=(
            "Example: An AI-powered telemedicine platform that connects rural "
            "patients with specialist doctors using real-time video consultations "
            "and AI-assisted preliminary diagnosis. The platform would focus on "
            "underserved communities in Southeast Asia..."
        ),
        height=150,
        key="startup_idea_input",
    )

    col_left, col_right = st.columns([3, 1])
    with col_left:
        verbose = st.checkbox("Enable verbose agent logging", value=False)
    with col_right:
        launch = st.button("🚀 Launch Crew", type="primary", use_container_width=True)

    if launch:
        if not startup_idea or len(startup_idea.strip()) < 10:
            st.error("❌ Please enter a startup idea (at least 10 characters).")
        elif not os.getenv("OPENAI_API_KEY") and not os.path.exists(
            os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
        ):
            st.error(
                "❌ No OpenAI API key found. Please set `OPENAI_API_KEY` in your "
                "`.env` file or environment variables."
            )
        else:
            # Run the crew
            st.markdown("---")
            st.markdown("### ⚡ Execution in Progress")

            progress_bar = st.progress(0, text="Initializing agents...")
            status_area = st.empty()

            try:
                from crew import run_crew

                # Progress simulation (actual execution is synchronous)
                progress_bar.progress(10, text="🤖 Agents assembling...")
                status_area.info("Building crew with 4 specialized agents...")

                progress_bar.progress(20, text="📊 Running Market Research...")
                result = run_crew(startup_idea.strip(), verbose=verbose)
                progress_bar.progress(100, text="✅ Complete!")

                if result["status"] == "completed":
                    status_area.success(
                        f"✅ Crew completed in {result['duration_seconds']:.1f}s! "
                        f"Run ID: {result['run_id']}"
                    )

                    # Store result in session state for other pages
                    st.session_state["last_result"] = result

                    # Show quick summary
                    m1, m2, m3, m4 = st.columns(4)
                    with m1:
                        st.metric(
                            "Duration",
                            f"{result['duration_seconds']:.0f}s",
                        )
                    with m2:
                        st.metric(
                            "Total Cost",
                            f"${result['cost_summary'].get('total_estimated_cost_usd', 0):.4f}",
                        )
                    with m3:
                        st.metric(
                            "Total Tokens",
                            f"{result['cost_summary'].get('total_tokens', 0):,}",
                        )
                    with m4:
                        st.metric(
                            "Tasks",
                            f"{result['analytics'].get('tasks_completed', 0)} done",
                        )

                    st.info("📊 Navigate to **Results & Analytics** in the sidebar to view detailed outputs.")

                else:
                    status_area.error(f"❌ Failed: {result.get('error', 'Unknown error')}")

            except Exception as e:
                progress_bar.progress(100, text="❌ Error")
                status_area.error(f"💥 Execution error: {str(e)}")


# ── PAGE: Results & Analytics ──────────────────────────────────
elif page == "📊 Results & Analytics":
    st.markdown("## 📊 Results & Analytics")

    result = st.session_state.get("last_result")

    if not result:
        st.info(
            "🔍 No recent run found. Go to **Launch Crew** to start a new execution, "
            "or browse **Run History** to load a past result."
        )
    else:
        st.success(f"Showing results for: **{result['startup_idea'][:80]}**")

        # Cost metrics
        st.markdown("### 💰 Cost Breakdown")
        cost = result.get("cost_summary", {})
        c1, c2, c3, c4, c5 = st.columns(5)
        with c1:
            st.metric("Model", cost.get("model", "N/A"))
        with c2:
            st.metric("Total Cost", f"${cost.get('total_estimated_cost_usd', 0):.4f}")
        with c3:
            st.metric("Total Tokens", f"{cost.get('total_tokens', 0):,}")
        with c4:
            st.metric("Prompt Tokens", f"{cost.get('total_prompt_tokens', 0):,}")
        with c5:
            st.metric("LLM Calls", str(cost.get("total_llm_calls", 0)))

        # Performance metrics
        st.markdown("### 📈 Performance Metrics")
        analytics = result.get("analytics", {})
        p1, p2, p3, p4 = st.columns(4)
        with p1:
            st.metric(
                "Execution Time",
                f"{analytics.get('total_execution_time_seconds', 0):.0f}s",
            )
        with p2:
            st.metric("Success Rate", f"{analytics.get('success_rate_percent', 0)}%")
        with p3:
            st.metric(
                "Avg Quality",
                f"{analytics.get('avg_quality_score', 0)}/100",
            )
        with p4:
            bottleneck = analytics.get("bottleneck")
            if bottleneck:
                st.metric("Bottleneck", bottleneck["task"][:20])

        # Task outputs
        st.markdown("### 📄 Task Outputs")
        task_outputs = result.get("task_outputs", {})
        for task_name, output in task_outputs.items():
            with st.expander(f"📋 {task_name}", expanded=False):
                st.markdown(output if output else "*No output captured*")

        # Guardrails
        st.markdown("### 🛡️ Guardrail Results")
        guardrails = result.get("guardrails", {})
        for task_name, gr in guardrails.items():
            icon = "✅" if gr.get("passed") else "⚠️"
            with st.expander(f"{icon} {task_name}", expanded=False):
                for detail in gr.get("details", []):
                    d_icon = "✅" if detail["passed"] else "❌"
                    st.markdown(f"  {d_icon} **{detail['rule']}**: {detail['message']}")


# ── PAGE: Run History ──────────────────────────────────────────
elif page == "📜 Run History":
    st.markdown("## 📜 Execution History")

    runs = history.list_runs(limit=50)

    if not runs:
        st.info("📭 No past runs found. Launch a crew to get started!")
    else:
        st.markdown(f"**{len(runs)} past run(s) found**")

        for run in runs:
            status = run.get("status", "unknown")
            icon = {"completed": "✅", "failed": "❌", "running": "⏳"}.get(
                status, "❓"
            )
            status_class = f"status-{status}"

            col1, col2, col3 = st.columns([3, 1, 1])
            with col1:
                st.markdown(
                    f"{icon} **{run.get('startup_idea', 'N/A')}** "
                    f"<span class='status-badge {status_class}'>{status}</span>",
                    unsafe_allow_html=True,
                )
            with col2:
                st.caption(run.get("timestamp", "")[:19])
            with col3:
                st.caption(f"${run.get('total_cost', 0):.4f}")

            # Load button
            if st.button(f"📂 Load", key=f"load_{run['run_id']}"):
                record = history.load_run(run["run_id"])
                if record:
                    st.session_state["last_result"] = {
                        "run_id": record.run_id,
                        "status": record.status,
                        "startup_idea": record.startup_idea,
                        "duration_seconds": record.duration_seconds,
                        "task_outputs": record.task_outputs,
                        "cost_summary": record.cost_summary,
                        "analytics": record.performance_report,
                        "guardrails": {},
                        "exports": {},
                    }
                    st.success(
                        f"Loaded run {record.run_id}! Go to **Results & Analytics** to view."
                    )
            st.markdown("---")


# ── PAGE: Export Reports ───────────────────────────────────────
elif page == "📥 Export Reports":
    st.markdown("## 📥 Export Reports")

    exports_dir = Path("data/exports")
    if not exports_dir.exists():
        st.info("📭 No exported reports found. Run a crew first!")
    else:
        files = sorted(exports_dir.glob("*"), reverse=True)
        if not files:
            st.info("📭 No exported reports found. Run a crew first!")
        else:
            st.markdown(f"**{len(files)} report file(s) available**")

            for f in files:
                col1, col2 = st.columns([4, 1])
                with col1:
                    icon = "📄" if f.suffix == ".md" else "📑" if f.suffix == ".pdf" else "📋"
                    st.markdown(f"{icon} **{f.name}** ({f.stat().st_size / 1024:.1f} KB)")
                with col2:
                    with open(f, "rb") as fp:
                        st.download_button(
                            label="⬇️ Download",
                            data=fp.read(),
                            file_name=f.name,
                            mime=(
                                "text/markdown"
                                if f.suffix == ".md"
                                else "application/pdf"
                                if f.suffix == ".pdf"
                                else "application/octet-stream"
                            ),
                            key=f"download_{f.name}",
                        )


# ── PAGE: About ────────────────────────────────────────────────
elif page == "ℹ️ About":
    st.markdown("""
    <div class="main-header">
        <h1>🚀 StartupForge AI</h1>
        <p>Multi-Agent Startup Strategy Generator</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### What is StartupForge AI?

    StartupForge AI is a multi-agent system built on **CrewAI** that generates
    comprehensive startup strategies. It uses 4 specialized AI agents working
    together to produce:

    1. **📊 Market Research** — TAM/SAM/SOM, competitor analysis, trends
    2. **📋 Business Plan** — Financial projections, revenue model, milestones
    3. **🎯 Pitch Deck** — 12-slide investor pitch content

    ### Custom Features (Beyond CrewAI)

    | Feature | Description |
    |---------|-------------|
    | 💰 **Cost Tracker** | Per-agent, per-task token & dollar cost breakdown |
    | 📊 **Performance Analytics** | Execution time, quality scores, bottleneck detection |
    | 🔄 **Execution History** | Persistent run storage with browse & compare |
    | 📁 **Report Export** | One-click PDF & Markdown report generation |
    | 🛡️ **Output Guardrails** | Automated quality validation (length, sections, placeholders) |

    ### Tech Stack

    | Component | Technology |
    |-----------|------------|
    | AI Framework | CrewAI |
    | LLM Provider | OpenAI (configurable) |
    | Backend API | FastAPI |
    | Dashboard | Streamlit |
    | PDF Export | fpdf2 |
    | Data | JSON (file-based) |

    ---
    *Built with ❤️ using CrewAI*
    """)


# ── Sidebar Footer ────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.markdown(
    """
    <div style="text-align: center; opacity: 0.6; font-size: 0.8rem;">
        Built with CrewAI + Streamlit<br/>
        v1.0.0
    </div>
    """,
    unsafe_allow_html=True,
)
