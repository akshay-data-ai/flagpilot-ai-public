# ==================================================
# PHASE 9F - PROFESSIONAL INTEGRATED DASHBOARD
# ==================================================

import gradio as gr
import pandas as pd
import html

print("FLAGPILOT AI - PROFESSIONAL DASHBOARD")
print("=" * 60)

PHASE_9F_COMPLETE = False

# --------------------------------------------------
# 1. Verify integration prerequisites
# --------------------------------------------------

assert PHASE_9_READY is True
assert PHASE_9B_COMPLETE is True
assert PHASE_9C_COMPLETE is True
assert PHASE_9D_COMPLETE is True
assert PHASE_9D2_COMPLETE is True
assert PHASE_9E_COMPLETE is True

ns = safe_namespace

assert ns["SAFE_STARTUP_MODE"] is True
assert ns["ALLOW_PRODUCTION"] is False

original_application = ns["app"]

print("[PASS] All integration prerequisites")

# --------------------------------------------------
# 2. Professional dashboard CSS
# --------------------------------------------------

FLAGPILOT_CSS = """
.gradio-container {
    max-width: 1500px !important;
    margin: auto !important;
}

.fp-header {
    background: linear-gradient(
        125deg, #0f172a, #172554
    );
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 26px;
    margin-bottom: 12px;
    color: white;
}

.fp-header h1 {
    color: #f8fafc !important;
    font-size: 30px;
    font-weight: 800;
    margin: 0;
}

.fp-subtitle {
    color: #cbd5e1;
    font-size: 14px;
    margin-top: 8px;
}

.fp-kpi-grid {
    display: grid;
    grid-template-columns:
        repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin: 14px 0;
}

.fp-kpi {
    background: #0f172a;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 20px;
    color: #f8fafc;
}

.fp-kpi-label {
    color: #94a3b8;
    font-size: 13px;
    margin-bottom: 10px;
}

.fp-kpi-value {
    font-size: 28px;
    font-weight: 800;
    line-height: 1.2;
}

.fp-kpi-caption {
    color: #94a3b8;
    font-size: 12px;
    margin-top: 8px;
}

.fp-green {
    color: #4ade80;
}

.fp-blue {
    color: #60a5fa;
}

.fp-notice {
    background: #172554;
    color: #dbeafe;
    padding: 16px;
    border-radius: 12px;
    border-left: 4px solid #60a5fa;
    margin: 10px 0;
}

.fp-warning {
    background: #422006;
    color: #fef3c7;
    padding: 16px;
    border-radius: 12px;
    border-left: 4px solid #f59e0b;
    margin: 10px 0;
}

.fp-footer {
    color: #64748b;
    text-align: center;
    font-size: 12px;
    padding: 20px;
}

@media (max-width: 900px) {
    .fp-kpi-grid {
        grid-template-columns:
            repeat(2, minmax(0, 1fr));
    }
}

@media (max-width: 480px) {
    .fp-kpi-grid {
        grid-template-columns: 1fr;
    }
}
"""

print("[PASS] Professional dashboard styling")

# --------------------------------------------------
# 3. Build header
# --------------------------------------------------

header_html = """
<div class="fp-header">
    <h1>🚩 FlagPilot AI</h1>
    <div class="fp-subtitle">
        Intelligent Feature Experimentation
        &amp; Release Governance
    </div>
    <div class="fp-subtitle">
        Flagsmith × Google Gemini AI
        | Toggle Wars Hackathon 2026
    </div>
    <div style="
        color:#4ade80;
        margin-top:14px;
        font-weight:600;
    ">
        ● SAFE MODE ACTIVE
        &nbsp; | &nbsp;
        Development Environment
    </div>
</div>
"""

# --------------------------------------------------
# 4. Build executive KPI cards
# --------------------------------------------------

metrics = ns["experiment_intelligence"]

kpi_html = f"""
<div class="fp-kpi-grid">

    <div class="fp-kpi">
        <div class="fp-kpi-label">
            Simulated Users
        </div>
        <div class="fp-kpi-value">
            {metrics["total_users"]}
        </div>
        <div class="fp-kpi-caption">
            Experiment sample size
        </div>
    </div>

    <div class="fp-kpi">
        <div class="fp-kpi-label">
            Relative Conversion Lift
        </div>
        <div class="fp-kpi-value fp-green">
            +{metrics["relative_lift"]:.2f}%
        </div>
        <div class="fp-kpi-caption">
            Express vs Standard
        </div>
    </div>

    <div class="fp-kpi">
        <div class="fp-kpi-label">
            Challenger Conversion
        </div>
        <div class="fp-kpi-value fp-blue">
            {metrics["challenger_conversion"]:.2f}%
        </div>
        <div class="fp-kpi-caption">
            Express Checkout
        </div>
    </div>

    <div class="fp-kpi">
        <div class="fp-kpi-label">
            Statistical P-value
        </div>
        <div class="fp-kpi-value">
            {metrics["p_value"]:.4f}
        </div>
        <div class="fp-kpi-caption">
            Simulated experiment
        </div>
    </div>

</div>
"""

print("[PASS] Executive KPI cards")

# --------------------------------------------------
# 5. Build recommendation panel
# --------------------------------------------------

recommendation_html = f"""
<div class="fp-notice">
    <h3>🧠 Recommended Action</h3>
    <strong>
        {html.escape(metrics["recommendation"])}
    </strong>
    <p>
        Express Checkout demonstrates promising
        performance within the simulated experiment.
        Human review and real-world validation
        remain necessary.
    </p>
</div>

<div class="fp-warning">
    🔒 Production rollout is blocked.
    This application does not authorize
    live feature changes.
</div>
"""

lifecycle_overview_html = """
<div class="fp-notice">
    <h3>Verified Management Lifecycle</h3>
    <p>
        <strong>
            OFF → ON → OFF
        </strong>
    </p>
    <p>
        One human-approved publication and one
        controlled rollback were performed in
        Flagsmith Development.
    </p>
    <p>
        Five historical management events verified.
    </p>
</div>
"""

# --------------------------------------------------
# 6. Define AI Assistant callback
# --------------------------------------------------

def professional_ai_assistant(question):

    question = str(question or "").strip()

    if not question:

        return "Please enter an experiment question."

    if len(question) > 2000:

        return "Please limit questions to 2000 characters."

    try:

        response = ns["ask_flagpilot"](question)

        return (
            str(response)
            + "\n\n---\n"
            + "**Governance:** Simulated data. "
            + "Human review required. "
            + "Production rollout blocked."
        )

    except Exception as error:

        print(
            "Assistant error:",
            type(error).__name__
        )

        return (
            "AI Assistant is temporarily unavailable. "
            "Please refer to the experiment metrics."
        )

# --------------------------------------------------
# 7. Define system health callback
# --------------------------------------------------

def professional_system_health():

    try:

        flags = ns[
            "flagsmith"
        ].get_environment_flags()

        banner = flags.is_feature_enabled(
            "flagpilot_demo_banner"
        )

        checkout = flags.is_feature_enabled(
            "checkout_experiment"
        )

        checkout_value = flags.get_feature_value(
            "checkout_experiment"
        )

        expected_configuration = (
            banner is False
            and checkout is True
            and checkout_value == "standard_checkout"
        )

        configuration_status = (
            "Matches expected configuration"
            if expected_configuration
            else "Configuration drift detected"
        )

        return f"""
## Flagsmith Connection: SUCCESS

- Environment: Development
- Demo banner enabled: {banner}
- Checkout experiment enabled: {checkout}
- Checkout default: {checkout_value}
- Configuration: **{configuration_status}**
- SDK access: Restricted wrapper
- Management writes: Disabled
- Production rollout: Blocked
"""

    except Exception as error:

        print(
            "Flagsmith connection error:",
            type(error).__name__
        )

        return """
## Flagsmith Connection: UNAVAILABLE

The current configuration could not be verified.

Production rollout remains blocked.
"""

# --------------------------------------------------
# 8. Build application
# --------------------------------------------------

with gr.Blocks(
    title="FlagPilot AI"
) as professional_app:

    gr.HTML(header_html)

    with gr.Tabs():

        # ==========================================
        # TAB 1 - EXECUTIVE OVERVIEW
        # ==========================================

        with gr.Tab("📊 Executive Overview"):

            gr.Markdown(
                "## Checkout Optimization Experiment"
            )

            gr.HTML(kpi_html)

            with gr.Row():

                with gr.Column(scale=3):

                    gr.Plot(
                        value=ns["fig"],
                        label="Conversion Performance"
                    )

                with gr.Column(scale=2):

                    gr.HTML(recommendation_html)

            gr.HTML(lifecycle_overview_html)

        # ==========================================
        # TAB 2 - EXPERIMENT INTELLIGENCE
        # ==========================================

        with gr.Tab("📈 Experiment Intelligence"):

            gr.Markdown(
                "## Statistical Experiment Evidence"
            )

            gr.HTML(kpi_html)

            gr.Markdown(
                "All results on this tab originate "
                "from simulated experiment data."
            )

            gr.Dataframe(
                value=ns["experiment_summary"],
                interactive=False,
                label="A/B Experiment Results"
            )

            gr.Dataframe(
                value=ns["intelligence_display_df"],
                interactive=False,
                label="Statistical Metrics"
            )

            gr.Plot(
                value=ns["fig"],
                label="Conversion Comparison"
            )

            gr.Markdown(
                ns["fallback_analysis"]
            )

        # ==========================================
        # TAB 3 - AI ANALYST
        # ==========================================

        with gr.Tab("🧠 AI Analyst"):

            gr.Markdown(
                "## AI-Powered Experiment Analysis\n"
                "Generate a fresh Gemini assessment "
                "of the verified experiment metrics."
            )

            ai_generate_button = gr.Button(
                "Generate Fresh AI Analysis",
                variant="primary"
            )

            ai_status = gr.Textbox(
                value="Rule-based startup assessment",
                label="Analysis Status",
                interactive=False
            )

            ai_output = gr.Markdown(
                value=ns["fallback_analysis"]
            )

            ai_generate_button.click(
                fn=ns[
                    "generate_enhanced_ai_analysis"
                ],
                inputs=None,
                outputs=[
                    ai_output,
                    ai_status
                ],
                api_name=False
            )

        # ==========================================
        # TAB 4 - AI ASSISTANT
        # ==========================================

        with gr.Tab("💬 AI Assistant"):

            gr.Markdown(
                "## Ask FlagPilot AI\n"
                "Your intelligent experimentation "
                "and release governance assistant."
            )

            assistant_question = gr.Textbox(
                label="Your Question",
                placeholder=(
                    "Should we deploy Express Checkout?"
                ),
                lines=3,
                max_lines=6
            )

            gr.Examples(
                examples=[
                    [
                        "Should we deploy "
                        "Express Checkout?"
                    ],
                    [
                        "Explain the conversion "
                        "improvement."
                    ],
                    [
                        "What risks should we "
                        "consider?"
                    ],
                    [
                        "Why is production "
                        "rollout blocked?"
                    ]
                ],
                inputs=assistant_question
            )

            assistant_button = gr.Button(
                "Ask FlagPilot AI",
                variant="primary"
            )

            assistant_output = gr.Markdown()

            assistant_button.click(
                fn=professional_ai_assistant,
                inputs=assistant_question,
                outputs=assistant_output,
                api_name=False
            )

            assistant_question.submit(
                fn=professional_ai_assistant,
                inputs=assistant_question,
                outputs=assistant_output,
                api_name=False
            )

        # ==========================================
        # TAB 5 - RELEASE GOVERNANCE
        # ==========================================

        with gr.Tab("🛡️ Release Governance"):

            gr.Markdown(
                "## Human Approval & Release Governance"
            )

            gr.HTML(recommendation_html)

            gr.Markdown(
                "**Important:** Approval applies only "
                "to the experiment recommendation. "
                "It does not authorize deployment."
            )

            reviewer_input = gr.Textbox(
                value="Demo Reviewer",
                label="Reviewer Label",
                placeholder="Enter reviewer name"
            )

            gr.Markdown(
                "Reviewer labels are self-reported."
            )

            approval_status_ui = gr.Textbox(
                value=ns["approval_status"],
                label="Current Review Status",
                interactive=False
            )

            with gr.Row():

                approve_button = gr.Button(
                    "✓ Approve Recommendation",
                    variant="primary"
                )

                reject_button = gr.Button(
                    "✕ Reject Recommendation",
                    variant="stop"
                )

            approval_message = gr.Textbox(
                label="Decision Result",
                interactive=False
            )

            approval_history_ui = gr.Dataframe(
                value=ns["audit_df"],
                interactive=False,
                label="Persistent Approval History"
            )

            approve_button.click(
                fn=ns[
                    "persistent_approve_action"
                ],
                inputs=reviewer_input,
                outputs=[
                    approval_status_ui,
                    approval_message,
                    approval_history_ui
                ],
                api_name=False
            )

            reject_button.click(
                fn=ns[
                    "persistent_reject_action"
                ],
                inputs=reviewer_input,
                outputs=[
                    approval_status_ui,
                    approval_message,
                    approval_history_ui
                ],
                api_name=False
            )

            approval_refresh = gr.Button(
                "Refresh Approval History"
            )

            approval_refresh.click(
                fn=ns[
                    "persistent_refresh_audit"
                ],
                inputs=None,
                outputs=approval_history_ui,
                api_name=False
            )

            gr.HTML("""
            <div class="fp-warning">
                🔒 Feature publication, rollback
                execution and production rollout
                are disabled in this application.
            </div>
            """)

        # ==========================================
        # TAB 6 - MANAGEMENT LIFECYCLE
        # ==========================================

        with gr.Tab("🚀 Management Lifecycle"):

            gr.Markdown(
                ns["management_summary_md"]
            )

            gr.HTML(
                ns["management_timeline_html"]
            )

            gr.Dataframe(
                value=ns[
                    "management_display_df"
                ],
                interactive=False,
                label="Management Event Evidence"
            )

            gr.Markdown(
                "### Full Management Audit Records"
            )

            gr.Dataframe(
                value=ns[
                    "management_audit_df"
                ],
                interactive=False
            )

        # ==========================================
        # TAB 7 - UNIFIED AUDIT CENTRE
        # ==========================================

        with gr.Tab("📋 Audit Centre"):

            gr.Markdown(
                "## Unified Audit Centre\n"
                "Actual management operations and "
                "simulated experiment reviews."
            )

            with gr.Row():

                unified_filter = gr.Dropdown(
                    choices=[
                        "All Events",
                        "Management Events",
                        "Human Reviews",
                        "Configuration Changes"
                    ],
                    value="All Events",
                    label="Audit Category"
                )

                unified_refresh = gr.Button(
                    "Refresh Audit"
                )

            unified_table = gr.Dataframe(
                value=ns[
                    "filter_unified_audit"
                ]("All Events"),
                interactive=False,
                label="Unified Audit History"
            )

            unified_filter.change(
                fn=ns["filter_unified_audit"],
                inputs=unified_filter,
                outputs=unified_table,
                api_name=False
            )

            unified_refresh.click(
                fn=ns["filter_unified_audit"],
                inputs=unified_filter,
                outputs=unified_table,
                api_name=False
            )

            gr.Markdown(
                "Human review history is saved "
                "persistently. Management history "
                "is reconstructed from verified "
                "API and notebook evidence. "
                "The audit store is not immutable "
                "or digitally signed."
            )

        # ==========================================
        # TAB 8 - SYSTEM HEALTH
        # ==========================================

        with gr.Tab("⚙️ System Health"):

            gr.Markdown(
                "## Application Integration Status"
            )

            health_df = pd.DataFrame([
                ["Application", "Ready"],
                ["Environment", "Development"],
                ["Experiment data", "Simulated"],
                ["AI client", "Initialized"],
                ["Flagsmith SDK", "Restricted"],
                ["Human approval storage", "Ready"],
                ["Management evidence", "Verified"],
                ["Event ingestion", "Blocked"],
                ["Feature modification", "Blocked"],
                ["Publication", "Blocked"],
                ["Rollback execution", "Blocked"],
                ["Production rollout", "Blocked"]
            ], columns=["Component", "Status"])

            gr.Dataframe(
                value=health_df,
                interactive=False
            )

            health_button = gr.Button(
                "Verify Live Flagsmith Connection",
                variant="primary"
            )

            health_output = gr.Markdown(
                "Live verification has not "
                "been requested on this page."
            )

            health_button.click(
                fn=professional_system_health,
                inputs=None,
                outputs=health_output,
                api_name=False
            )

    gr.HTML("""
    <div class="fp-footer">
        FlagPilot AI |
        Powered by Flagsmith and Google Gemini AI |
        Toggle Wars Hackathon 2026
        <br>
        Human-governed experimentation.
        No autonomous production deployment.
    </div>
    """)

print("[PASS] Integrated dashboard created")

# --------------------------------------------------
# 9. Verify final dashboard structure
# --------------------------------------------------

assert isinstance(
    professional_app,
    gr.Blocks
)

professional_config = professional_app.config

professional_components = (
    professional_config.get(
        "components", []
    )
)

professional_handlers = (
    professional_config.get(
        "dependencies", []
    )
)

professional_tabs = [
    component
    for component in professional_components
    if component.get("type") in [
        "tab",
        "tabitem"
    ]
]

assert len(professional_tabs) == 8

assert len(professional_handlers) >= 9

print("\nPROFESSIONAL DASHBOARD TABS")
print("=" * 60)

for component in professional_tabs:

    print(
        "[TAB]",
        component.get(
            "props", {}
        ).get("label")
    )

# --------------------------------------------------
# 10. Verify safety restrictions
# --------------------------------------------------

restrictions = [
    "ALLOW_EVENT_INGESTION",
    "ALLOW_DRAFT_CREATION",
    "ALLOW_FEATURE_MODIFICATION",
    "ALLOW_PUBLICATION",
    "ALLOW_ROLLBACK",
    "ALLOW_PRODUCTION"
]

for restriction in restrictions:

    assert ns[restriction] is False

assert "BLOCKED" in ns[
    "request_production_rollout"
]()

assert ns["app"] is original_application

print("\n[PASS] Safety restrictions preserved")
print("[PASS] Original application preserved")

# --------------------------------------------------
# 11. Register integrated application
# --------------------------------------------------

ns["professional_app"] = professional_app

ns["FLAGPILOT_CSS"] = FLAGPILOT_CSS

ns["professional_ai_assistant"] = (
    professional_ai_assistant
)

ns["professional_system_health"] = (
    professional_system_health
)

# --------------------------------------------------
# 12. Final summary
# --------------------------------------------------

PHASE_9F_COMPLETE = True

print("\nPHASE 9F DASHBOARD SUMMARY")
print("=" * 60)

print("Professional dashboard: CREATED")
print("Executive KPI cards: CREATED")
print("Responsive styling: CREATED")
print("Experiment Intelligence: INTEGRATED")
print("Enhanced AI Analyst: INTEGRATED")
print("AI Assistant: INTEGRATED")
print("Persistent approvals: BOUND")
print("Management Lifecycle: INTEGRATED")
print("Unified Audit Centre: INTEGRATED")
print("System Health: INTEGRATED")

print("\nDashboard tabs:", len(professional_tabs))

print(
    "UI components:",
    len(professional_components)
)

print(
    "Event handlers:",
    len(professional_handlers)
)

print("Production rollout: BLOCKED")
print("Management writes: BLOCKED")

print("\nPHASE 9F - DASHBOARD CREATED!")
print("=" * 60)

print("Phase 9F Complete:", PHASE_9F_COMPLETE)

print("Professional dashboard launch: Pending")
print("Browser functionality tests: Pending")
print("Existing dashboard preserved.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")