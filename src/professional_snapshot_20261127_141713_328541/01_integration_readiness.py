from flagpilot_runtime import display
# ==================================================
# PHASE 9A - APPLICATION INTEGRATION READINESS
# ==================================================

import pandas as pd
import gradio as gr

print("FLAGPILOT AI - APPLICATION INTEGRATION")
print("=" * 60)

PHASE_9_READY = False

# --------------------------------------------------
# 1. Verify startup prerequisites
# --------------------------------------------------

assert STARTUP_ENVIRONMENT_READY is True
assert FRESH_RUNTIME_RESTORATION_COMPLETE is True
assert STARTUP_LAUNCH_COMPLETE is True

print("[PASS] Startup environment")
print("[PASS] Application restoration")
print("[PASS] Dashboard launch")

ns = safe_namespace

# --------------------------------------------------
# 2. Verify existing application
# --------------------------------------------------

assert isinstance(ns["app"], gr.Blocks)

required_variables = [
    "df",
    "simulation_df",
    "experiment_summary",
    "recommendation",
    "audit_df",
    "audit_log",
    "approval_status",
    "management_audit_df",
    "flagsmith",
    "ai_client",
    "fig",
    "ai_analysis"
]

print("\nAPPLICATION DEPENDENCIES")
print("=" * 60)

for variable in required_variables:

    assert variable in ns, (
        f"Missing dependency: {variable}"
    )

    print(f"[PASS] {variable}")

# --------------------------------------------------
# 3. Inspect management audit evidence
# --------------------------------------------------

management_df = ns["management_audit_df"]

assert isinstance(management_df, pd.DataFrame)
assert len(management_df) == 5

print("\nMANAGEMENT AUDIT DATA")
print("=" * 60)

print("Total management events:", len(management_df))

print("\nManagement audit columns:")

for column in management_df.columns:
    print("-", column)

print("\nManagement lifecycle preview:")

display(management_df)

# --------------------------------------------------
# 4. Inspect human approval audit data
# --------------------------------------------------

print("\nHUMAN APPROVAL DATA")
print("=" * 60)

print("Current approval status:", ns["approval_status"])
print("Historical approval records:", len(ns["audit_log"]))

print("\nApproval audit columns:")

for column in ns["audit_df"].columns:
    print("-", column)

display(ns["audit_df"])

# --------------------------------------------------
# 5. Inspect existing dashboard structure
# --------------------------------------------------

app_config = ns["app"].config

components = app_config.get("components", [])
dependencies = app_config.get("dependencies", [])

tabs = [
    component
    for component in components
    if component.get("type") in ["tab", "tabitem"]
]

print("\nEXISTING DASHBOARD STRUCTURE")
print("=" * 60)

for tab in tabs:
    print(
        "[TAB]",
        tab.get("props", {}).get("label", "Unnamed")
    )

print("\nDashboard tabs:", len(tabs))
print("UI components:", len(components))
print("Event handlers:", len(dependencies))

# --------------------------------------------------
# 6. Verify safety policy
# --------------------------------------------------

print("\nSAFETY POLICY VERIFICATION")
print("=" * 60)

restrictions = [
    "ALLOW_EVENT_INGESTION",
    "ALLOW_DRAFT_CREATION",
    "ALLOW_FEATURE_MODIFICATION",
    "ALLOW_PUBLICATION",
    "ALLOW_ROLLBACK",
    "ALLOW_PRODUCTION"
]

assert ns["SAFE_STARTUP_MODE"] is True

for restriction in restrictions:

    assert ns[restriction] is False

    print(f"[BLOCKED] {restriction}")

# --------------------------------------------------
# 7. Integration readiness summary
# --------------------------------------------------

PHASE_9_READY = True

print("\nPHASE 9 READINESS SUMMARY")
print("=" * 60)

print("Application restoration: VERIFIED")
print("Existing dashboard: VERIFIED")
print("Experiment data: AVAILABLE")
print("Management evidence: AVAILABLE")
print("Human approval audit: AVAILABLE")
print("AI client: AVAILABLE")
print("Flagsmith SDK: AVAILABLE")
print("Safety restrictions: VERIFIED")

print("\nSimulation users:", len(ns["simulation_df"]))
print("Management events:", len(management_df))
print("Existing dashboard tabs:", len(tabs))

print("\nPHASE 9 - READY FOR INTEGRATION!")
print("=" * 60)

print("Phase 9 Ready:", PHASE_9_READY)

print("No experiment data regenerated.")
print("No new Gemini API requests.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")
print("Existing dashboard preserved.")