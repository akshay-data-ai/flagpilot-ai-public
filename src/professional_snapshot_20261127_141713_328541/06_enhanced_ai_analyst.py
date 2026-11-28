from flagpilot_runtime import display
# ==================================================
# PHASE 9E - ENHANCED AI ANALYST
# ==================================================

import pandas as pd
import gradio as gr

from datetime import datetime, timezone

print("FLAGPILOT AI - ENHANCED AI ANALYST")
print("=" * 60)

PHASE_9E_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert PHASE_9_READY is True
assert PHASE_9B_COMPLETE is True
assert PHASE_9C_COMPLETE is True
assert PHASE_9D_COMPLETE is True
assert PHASE_9D2_COMPLETE is True

ns = safe_namespace

assert ns["SAFE_STARTUP_MODE"] is True
assert ns["ALLOW_PRODUCTION"] is False

print("[PASS] Integration prerequisites")

# --------------------------------------------------
# 2. Build structured experiment intelligence
# --------------------------------------------------

def build_experiment_intelligence():

    data = ns["simulation_df"]

    control_rate = float(ns["control_rate"])
    challenger_rate = float(ns["challenger_rate"])

    absolute_lift = (
        challenger_rate - control_rate
    ) * 100

    return {
        "experiment": (
            "Checkout Optimization Experiment"
        ),
        "environment": "Development",
        "data_source": "Simulated",
        "total_users": len(data),
        "control_users": 43,
        "challenger_users": 57,
        "control_purchases": int(
            ns["control_purchases"]
        ),
        "challenger_purchases": int(
            ns["challenger_purchases"]
        ),
        "control_conversion": round(
            control_rate * 100, 2
        ),
        "challenger_conversion": round(
            challenger_rate * 100, 2
        ),
        "relative_lift": round(
            float(ns["relative_lift"]), 2
        ),
        "absolute_lift_pp": round(
            absolute_lift, 2
        ),
        "p_value": float(ns["p_value"]),
        "recommendation": str(
            ns["recommendation"][
                "Recommended Action"
            ]
        ),
        "human_review_required": True,
        "production_rollout_allowed": False
    }


experiment_intelligence = (
    build_experiment_intelligence()
)

# Verify frozen experiment data.

variant_counts = (
    ns["simulation_df"]["Checkout Variant"]
    .value_counts()
)

assert variant_counts.get(
    "standard_checkout", 0
) == experiment_intelligence["control_users"]

assert variant_counts.get(
    "express_checkout", 0
) == experiment_intelligence["challenger_users"]

assert experiment_intelligence[
    "total_users"
] == 100

assert experiment_intelligence[
    "production_rollout_allowed"
] is False

print("[PASS] Structured experiment intelligence")

print("\nEXPERIMENT METRICS")
print("=" * 60)

for key, value in experiment_intelligence.items():
    print(f"{key}: {value}")

# --------------------------------------------------
# 3. Create statistical interpretation
# --------------------------------------------------

def build_statistical_assessment(metrics):

    if metrics["p_value"] < 0.05:

        statistical_result = (
            "The simulated experiment shows a "
            "statistically significant difference "
            "at the nominal 5% significance level."
        )

    else:

        statistical_result = (
            "The simulated experiment does not "
            "establish statistical significance "
            "at the 5% significance level."
        )

    return {
        "statistical_result": statistical_result,
        "sample_limitation": (
            "Only 100 simulated users were evaluated."
        ),
        "business_limitation": (
            "Synthetic conversion improvements "
            "do not establish real-world revenue "
            "or customer impact."
        ),
        "decision": (
            "Human review and controlled real-world "
            "validation are required."
        )
    }


statistical_assessment = (
    build_statistical_assessment(
        experiment_intelligence
    )
)

print("[PASS] Statistical assessment")

# --------------------------------------------------
# 4. Build structured AI prompt
# --------------------------------------------------

def build_enhanced_analysis_prompt(metrics):

    return f"""
You are FlagPilot AI, an enterprise feature
experimentation and release governance assistant.

Analyze this experiment using only the supplied
facts. Do not invent business revenue, customer
metrics, confidence intervals or sample sizes.

EXPERIMENT
Name: {metrics["experiment"]}
Environment: {metrics["environment"]}
Data source: {metrics["data_source"]}

RESULTS
Total users: {metrics["total_users"]}
Control users: {metrics["control_users"]}
Challenger users: {metrics["challenger_users"]}
Control purchases: {metrics["control_purchases"]}
Challenger purchases: {metrics["challenger_purchases"]}

Control conversion:
{metrics["control_conversion"]}%

Challenger conversion:
{metrics["challenger_conversion"]}%

Relative lift:
{metrics["relative_lift"]}%

Absolute lift:
{metrics["absolute_lift_pp"]} percentage points

P-value:
{metrics["p_value"]}

Rule-based recommendation:
{metrics["recommendation"]}

GOVERNANCE
Human review is required.
Production rollout is blocked.
The analysis cannot modify feature flags.
The experiment uses synthetic data.

Return a concise professional Markdown report
with these six sections:

1. Executive Summary
2. Statistical Evidence
3. Potential Business Impact
4. Risks and Limitations
5. Recommended Next Steps
6. Release Governance

Distinguish statistical significance within the
simulation from evidence of real customer impact.

Do not recommend immediate production deployment.
Do not claim to have executed any feature changes.
"""


enhanced_prompt = build_enhanced_analysis_prompt(
    experiment_intelligence
)

assert "synthetic data" in enhanced_prompt.lower()

assert "production rollout is blocked" in (
    enhanced_prompt.lower()
)

print("[PASS] Structured AI analysis prompt")

# --------------------------------------------------
# 5. Build deterministic fallback assessment
# --------------------------------------------------

def build_fallback_analysis(metrics):

    assessment = build_statistical_assessment(
        metrics
    )

    return f"""
## 1. Executive Summary

Express Checkout achieved a higher conversion
rate than Standard Checkout in the simulated
experiment.

**Recommendation:** {metrics["recommendation"]}

## 2. Statistical Evidence

- Total users: {metrics["total_users"]}
- Control conversion: {metrics["control_conversion"]}%
- Challenger conversion: {metrics["challenger_conversion"]}%
- Relative lift: {metrics["relative_lift"]}%
- Absolute lift: {metrics["absolute_lift_pp"]} pp
- P-value: {metrics["p_value"]:.4f}

{assessment["statistical_result"]}

## 3. Potential Business Impact

Improved checkout conversion could potentially
benefit an e-commerce business. Actual financial
impact has not been established.

## 4. Risks and Limitations

- {assessment["sample_limitation"]}
- {assessment["business_limitation"]}
- Real customer outcomes remain unverified.

## 5. Recommended Next Steps

1. Review the experiment methodology.
2. Validate results using real customer traffic.
3. Monitor conversion and operational risks.
4. Obtain appropriate release authorization.

## 6. Release Governance

Human review is required.

**Production rollout: BLOCKED**

No feature configuration changes are authorized
by this analysis.

---

*Source: Rule-based experiment assessment.
This is not a fresh Gemini-generated response.*
"""


fallback_analysis = build_fallback_analysis(
    experiment_intelligence
)

assert len(fallback_analysis) > 0

print("[PASS] Rule-based fallback analysis")

# --------------------------------------------------
# 6. Define enhanced Gemini analysis callback
# --------------------------------------------------

def generate_enhanced_ai_analysis():

    metrics = build_experiment_intelligence()

    prompt = build_enhanced_analysis_prompt(
        metrics
    )

    try:

        response = ns[
            "generate_ai_response"
        ](prompt)

        if not isinstance(response, str):

            raise ValueError(
                "Unexpected AI response format"
            )

        response = response.strip()

        if not response:

            raise ValueError("Empty AI response")

        normalized_response = response.lower()

        error_indicators = [
            "resource_exhausted",
            "permission_denied",
            "api key not valid",
            "unable to generate",
            "error generating",
            "all models failed",
            "ai is currently unavailable"
        ]

        if any(
            indicator in normalized_response
            for indicator in error_indicators
        ):

            raise RuntimeError(
                "AI response unavailable"
            )

        # This fixed notice is independent of
        # any text returned by the AI model.

        governance_notice = """

---

### Mandatory Governance Notice

- Experiment data: **Simulated**
- Human review: **Required**
- Feature configuration changes: **Blocked**
- Production rollout: **Blocked**

AI output is advisory and must be reviewed.
"""

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%d %b %Y, %H:%M:%S UTC")

        return (
            response + governance_notice,
            f"AI response received | {timestamp}"
        )

    except Exception as error:

        print(
            "AI analysis unavailable:",
            type(error).__name__
        )

        return (
            build_fallback_analysis(metrics),
            "Rule-based fallback | AI unavailable"
        )


print("[PASS] Enhanced AI analysis callback")

# --------------------------------------------------
# 7. Create experiment metrics table
# --------------------------------------------------

intelligence_display_df = pd.DataFrame([
    {
        "Metric": "Total simulated users",
        "Value": str(
            experiment_intelligence["total_users"]
        )
    },
    {
        "Metric": "Control conversion",
        "Value": (
            f"{experiment_intelligence['control_conversion']}%"
        )
    },
    {
        "Metric": "Challenger conversion",
        "Value": (
            f"{experiment_intelligence['challenger_conversion']}%"
        )
    },
    {
        "Metric": "Relative lift",
        "Value": (
            f"{experiment_intelligence['relative_lift']}%"
        )
    },
    {
        "Metric": "Absolute lift",
        "Value": (
            f"{experiment_intelligence['absolute_lift_pp']} pp"
        )
    },
    {
        "Metric": "P-value",
        "Value": (
            f"{experiment_intelligence['p_value']:.4f}"
        )
    },
    {
        "Metric": "Data source",
        "Value": "Simulated"
    },
    {
        "Metric": "Production rollout",
        "Value": "Blocked"
    }
])

print("\nEXPERIMENT INTELLIGENCE TABLE")
print("=" * 60)

display(intelligence_display_df)

# --------------------------------------------------
# 8. Create enhanced AI Analyst UI module
# --------------------------------------------------

with gr.Blocks() as enhanced_analyst_preview:

    gr.Markdown(
        "# Experiment Intelligence\n"
        "AI-powered statistical analysis and "
        "release decision support."
    )

    gr.Dataframe(
        value=intelligence_display_df,
        interactive=False,
        label="Verified Experiment Metrics"
    )

    generate_analysis_button = gr.Button(
        "Generate Fresh AI Analysis",
        variant="primary"
    )

    analysis_status = gr.Textbox(
        value="Rule-based startup assessment",
        label="Analysis Status",
        interactive=False
    )

    analysis_output = gr.Markdown(
        value=fallback_analysis
    )

    generate_analysis_button.click(
        fn=generate_enhanced_ai_analysis,
        inputs=None,
        outputs=[
            analysis_output,
            analysis_status
        ],
        api_name=False
    )

assert isinstance(
    enhanced_analyst_preview,
    gr.Blocks
)

print("[PASS] Enhanced AI Analyst UI created")

# --------------------------------------------------
# 9. Test deterministic components
# --------------------------------------------------

print("\nAI ANALYST TESTS")
print("=" * 60)

assert experiment_intelligence[
    "control_purchases"
] == 4

assert experiment_intelligence[
    "challenger_purchases"
] == 18

print("[PASS] Purchase metrics")

assert experiment_intelligence[
    "control_conversion"
] == 9.30

assert experiment_intelligence[
    "challenger_conversion"
] == 31.58

print("[PASS] Conversion metrics")

assert experiment_intelligence[
    "absolute_lift_pp"
] == 22.28

print("[PASS] Absolute conversion lift")

assert experiment_intelligence[
    "relative_lift"
] == 239.47

print("[PASS] Relative conversion lift")

assert "simulated" in fallback_analysis.lower()

print("[PASS] Synthetic data disclosure")

assert "BLOCKED" in fallback_analysis

print("[PASS] Production rollout restriction")

# --------------------------------------------------
# 10. Register integration assets
# --------------------------------------------------

ns["build_experiment_intelligence"] = (
    build_experiment_intelligence
)

ns["experiment_intelligence"] = (
    experiment_intelligence
)

ns["build_statistical_assessment"] = (
    build_statistical_assessment
)

ns["build_enhanced_analysis_prompt"] = (
    build_enhanced_analysis_prompt
)

ns["build_fallback_analysis"] = (
    build_fallback_analysis
)

ns["generate_enhanced_ai_analysis"] = (
    generate_enhanced_ai_analysis
)

ns["fallback_analysis"] = fallback_analysis

ns["intelligence_display_df"] = (
    intelligence_display_df
)

ns["enhanced_analyst_preview"] = (
    enhanced_analyst_preview
)

# --------------------------------------------------
# 11. Final summary
# --------------------------------------------------

PHASE_9E_COMPLETE = True

print("\nPHASE 9E INTEGRATION SUMMARY")
print("=" * 60)

print("Experiment intelligence: CREATED")
print("Statistical assessment: CREATED")
print("Structured AI prompt: CREATED")
print("Rule-based fallback: READY")
print("Enhanced AI callback: REGISTERED")
print("Experiment metrics table: CREATED")
print("Enhanced AI Analyst UI: CREATED")
print("Deterministic tests: 6/6 PASSED")

print("\nHuman review: REQUIRED")
print("Production rollout: BLOCKED")

print("\nPHASE 9E - COMPLETED SUCCESSFULLY!")
print("=" * 60)

print("Phase 9E Complete:", PHASE_9E_COMPLETE)

print("Live Gemini callback testing: Pending")
print("Existing dashboard preserved.")
print("No experiment data regenerated.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")