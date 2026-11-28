"""
FlagPilot AI - Consolidated Safe Startup

Restores saved experiment data, management evidence,
application functions, API clients, governance
restrictions and the Gradio dashboard.

Does not launch a public URL automatically.
Does not replay experiment event ingestion.
Does not replay management publication or rollback.
"""


# ==========================================================
# 01_startup_preparation
# ==========================================================


# ==================================================
# FLAGPILOT AI - SAFE APPLICATION STARTUP
# ==================================================

import ast
import json
import hashlib
import inspect
import symtable
import time
import math
import types
import builtins

import pandas as pd
import numpy as np
import gradio as gr
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import datetime, timezone
from flagpilot_runtime import userdata
from flagpilot_runtime import display, Markdown

print("FLAGPILOT AI - SAFE APPLICATION STARTUP")
print("=" * 60)

APPLICATION_STARTUP_COMPLETE = False

# --------------------------------------------------
# 1. Initialize safety configuration
# --------------------------------------------------

SAFE_STARTUP_MODE = True

ALLOW_EVENT_INGESTION = False
ALLOW_DRAFT_CREATION = False
ALLOW_FEATURE_MODIFICATION = False
ALLOW_PUBLICATION = False
ALLOW_ROLLBACK = False
ALLOW_PRODUCTION = False

print("Safe startup configuration initialized.")

# --------------------------------------------------
# 2. Connect Google Drive
# --------------------------------------------------

PROJECT_DIR = Path(
    str(__import__("flagpilot_runtime").project_directory())
)

if not PROJECT_DIR.exists():

    print("Portable project storage available.")

assert PROJECT_DIR.exists()

CONFIG_DIR = PROJECT_DIR / "config"
SOURCE_DIR = PROJECT_DIR / "src"
BACKUP_DIR = PROJECT_DIR / "backups"
AUDIT_DIR = PROJECT_DIR / "audit"

print("Persistent storage: AVAILABLE")

# --------------------------------------------------
# 3. Load and verify source snapshots
# --------------------------------------------------

def startup_load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def startup_verify_snapshot(
    pointer_name,
    manifest_name
):

    pointer = startup_load_json(
        CONFIG_DIR / pointer_name
    )

    snapshot = (
        PROJECT_DIR / pointer["relative_path"]
    ).resolve()

    assert snapshot.is_relative_to(
        SOURCE_DIR.resolve()
    )

    assert snapshot.is_dir()

    manifest = startup_load_json(
        snapshot / manifest_name
    )

    for filename, metadata in manifest["files"].items():

        assert Path(filename).name == filename

        file_path = snapshot / filename

        assert file_path.is_file()

        calculated_hash = hashlib.sha256(
            file_path.read_bytes()
        ).hexdigest()

        assert calculated_hash == metadata["sha256"], (
            f"Integrity verification failed: {filename}"
        )

        print(f"[VERIFIED] {filename}")

    return snapshot, manifest


print("\nAPPLICATION SOURCE VERIFICATION")
print("=" * 60)

application_source_dir, application_manifest = (
    startup_verify_snapshot(
        "latest_source_snapshot.json",
        "source_manifest.json"
    )
)

print("\nDASHBOARD SOURCE VERIFICATION")
print("=" * 60)

dashboard_source_dir, dashboard_manifest = (
    startup_verify_snapshot(
        "latest_dashboard_snapshot.json",
        "dashboard_manifest.json"
    )
)

# --------------------------------------------------
# 4. Load application function definitions
# --------------------------------------------------

function_source = (
    application_source_dir
    / "flagpilot_functions.py"
).read_text(encoding="utf-8")

function_tree = ast.parse(function_source)

# Only function definitions and documentation
# are expected in the saved function file.

for node in function_tree.body:

    assert isinstance(
        node,
        (ast.FunctionDef, ast.Expr)
    ), "Unexpected top-level source statement."

    if isinstance(node, ast.Expr):

        assert isinstance(
            node.value, ast.Constant
        )

        assert isinstance(
            node.value.value, str
        )

    if isinstance(node, ast.FunctionDef):

        assert not node.decorator_list, (
            "Unexpected function decorator."
        )

        for default in (
            node.args.defaults
            + node.args.kw_defaults
        ):

            if default is not None:

                ast.literal_eval(default)

# Load definitions into a separate namespace.

startup_namespace = {
    "__name__": "__main__",
    "pd": pd,
    "np": np,
    "gr": gr,
    "plt": plt,
    "json": json,
    "hashlib": hashlib,
    "Path": Path,
    "time": time,
    "math": math,
    "datetime": datetime,
    "timezone": timezone,
    "display": display,
    "Markdown": Markdown,
    "PROJECT_DIR": PROJECT_DIR,
    "CONFIG_DIR": CONFIG_DIR,
    "BACKUP_DIR": BACKUP_DIR,
    "AUDIT_DIR": AUDIT_DIR,
    "SAFE_STARTUP_MODE": True,
    "ALLOW_EVENT_INGESTION": False,
    "ALLOW_DRAFT_CREATION": False,
    "ALLOW_FEATURE_MODIFICATION": False,
    "ALLOW_PUBLICATION": False,
    "ALLOW_ROLLBACK": False,
    "ALLOW_PRODUCTION": False
}

exec(
    compile(
        function_tree,
        "flagpilot_functions.py",
        "exec"
    ),
    startup_namespace
)

for name in application_manifest["functions"]:

    assert callable(
        startup_namespace.get(name)
    )

print("\nApplication function definitions: RESTORED")

# --------------------------------------------------
# 5. Restore experiment and management data
# --------------------------------------------------

restored_data = startup_namespace[
    "restore_experiment_snapshot"
]()

startup_namespace.update(restored_data)

(
    restored_management_report,
    restored_management_df
) = startup_namespace[
    "restore_management_evidence"
]()

startup_namespace.update({
    "management_audit_report":
        restored_management_report,

    "management_audit_df":
        restored_management_df,

    "DATA_RESTORATION_COMPLETE": True
})

print("\nPersistent data restoration: PASSED")

# --------------------------------------------------
# 6. Restore AI model configuration
# --------------------------------------------------

ai_configuration = startup_load_json(
    application_source_dir / "ai_config.json"
)

startup_namespace["AI_MODELS"] = (
    ai_configuration["models"]
)

print("AI model configuration: RESTORED")

# --------------------------------------------------
# 7. Inspect initialization and dashboard source
# --------------------------------------------------

source_files = [
    "flagsmith_init.py",
    "gemini_init.py",
    "flagpilot_dashboard.py"
]

startup_sources = {}

blocked_methods = {
    "track_event",
    "post",
    "patch",
    "put",
    "delete",
    "launch",
    "set_feature_state"
}

print("\nSTARTUP SOURCE SAFETY CHECK")
print("=" * 60)

for filename in source_files:

    source = (
        dashboard_source_dir / filename
    ).read_text(encoding="utf-8")

    tree = ast.parse(source)

    for node in ast.walk(tree):

        if isinstance(node, ast.Call):

            if isinstance(
                node.func, ast.Attribute
            ):

                assert (
                    node.func.attr
                    not in blocked_methods
                ), (
                    f"Blocked operation in {filename}: "
                    f"{node.func.attr}"
                )

    startup_sources[filename] = source

    print(f"[PASS] {filename}")

# --------------------------------------------------
# 8. Identify remaining function dependencies
# --------------------------------------------------

def find_missing_globals(namespace, source):

    table = symtable.symtable(
        source,
        "startup_source",
        "exec"
    )

    available = (
        set(namespace)
        | set(dir(builtins))
    )

    missing = set()

    def inspect_table(current):

        for symbol in current.get_symbols():

            if (
                symbol.is_global()
                and symbol.is_referenced()
                and symbol.get_name() not in available
            ):

                missing.add(
                    symbol.get_name()
                )

        for child in current.get_children():

            inspect_table(child)

    for child in table.get_children():

        inspect_table(child)

    return sorted(missing)


missing_globals = find_missing_globals(
    startup_namespace,
    function_source
)

print("\nREMAINING RUNTIME DEPENDENCIES")
print("=" * 60)

if missing_globals:

    for name in missing_globals:

        print("[DEPENDENCY]", name)

else:

    print("No unresolved function globals found.")

# --------------------------------------------------
# 9. Confirm restored datasets and functions
# --------------------------------------------------

required_data = [
    "df",
    "simulation_df",
    "experiment_summary",
    "audit_df",
    "management_audit_report",
    "management_audit_df",
    "control_rate",
    "challenger_rate",
    "relative_lift",
    "p_value",
    "recommendation"
]

for name in required_data:

    assert name in startup_namespace, (
        f"Missing restored data: {name}"
    )

required_functions = [
    "generate_recommendation",
    "generate_ai_response",
    "ask_flagpilot",
    "get_dashboard_summary",
    "review_recommendation",
    "check_flagsmith_connection"
]

for name in required_functions:

    assert callable(
        startup_namespace.get(name)
    )

# --------------------------------------------------
# 10. Final startup preparation report
# --------------------------------------------------

STARTUP_PREPARATION_COMPLETE = True

print("\nSAFE APPLICATION STARTUP SUMMARY")
print("=" * 60)

print(
    "Application functions restored:",
    application_manifest["function_count"]
)

print(
    "Simulation users:",
    len(startup_namespace["simulation_df"])
)

print(
    "Management audit events:",
    len(startup_namespace["management_audit_df"])
)

print(
    "AI models configured:",
    len(startup_namespace["AI_MODELS"])
)

print(
    "Unresolved function dependencies:",
    len(missing_globals)
)

print("Source integrity verification: PASSED")
print("Persistent data restoration: PASSED")
print("Direct write-operation screening: PASSED")

print("\nSTARTUP PREPARATION COMPLETED!")
print("=" * 60)

print(
    "Startup Preparation Complete:",
    STARTUP_PREPARATION_COMPLETE
)

print("Full Application Startup Complete: False")
print("Gemini initialization: Pending")
print("Flagsmith SDK initialization: Pending")
print("Dashboard reconstruction: Pending")
print("Production rollout: Blocked by configuration")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes performed.")
print("No Gradio application launched.")


# ==========================================================
# 02_runtime_dependencies
# ==========================================================


# ==================================================
# FLAGPILOT AI - RUNTIME DEPENDENCY RESOLUTION
# ==================================================

import json
import ast
import copy
import inspect
import numpy as np

from google import genai
from google.genai import errors
from flagpilot_runtime import userdata

print("FLAGPILOT AI - RUNTIME DEPENDENCY RESOLUTION")
print("=" * 60)

DEPENDENCY_RESOLUTION_COMPLETE = False

# --------------------------------------------------
# 1. Verify startup preparation
# --------------------------------------------------

assert STARTUP_PREPARATION_COMPLETE is True
assert isinstance(startup_namespace, dict)

print("Startup preparation: VERIFIED")

# --------------------------------------------------
# 2. Restore Gemini dependencies
# --------------------------------------------------

startup_namespace["genai"] = genai
startup_namespace["errors"] = errors
startup_namespace["userdata"] = userdata

print("\nGEMINI INITIALIZATION")
print("=" * 60)

exec(
    compile(
        startup_sources["gemini_init.py"],
        "gemini_init.py",
        "exec"
    ),
    startup_namespace
)

assert startup_namespace.get("ai_client") is not None

print("[PASS] ai_client initialized")
print("[PASS] Gemini error handling restored")

# --------------------------------------------------
# 3. Restore Flagsmith SDK initialization
# --------------------------------------------------

print("\nFLAGSMITH SDK INITIALIZATION")
print("=" * 60)

from flagsmith import Flagsmith

startup_namespace["Flagsmith"] = Flagsmith

exec(
    compile(
        startup_sources["flagsmith_init.py"],
        "flagsmith_init.py",
        "exec"
    ),
    startup_namespace
)

assert startup_namespace.get("flagsmith") is not None

print("[PASS] Flagsmith SDK initialized")

# --------------------------------------------------
# 4. Restore experiment purchase counts
# --------------------------------------------------

print("\nEXPERIMENT METRIC RESTORATION")
print("=" * 60)

control_count = (
    startup_namespace["control_users"]
    * startup_namespace["control_rate"]
)

challenger_count = (
    startup_namespace["challenger_users"]
    * startup_namespace["challenger_rate"]
)

assert np.isclose(
    control_count,
    round(control_count)
)

assert np.isclose(
    challenger_count,
    round(challenger_count)
)

startup_namespace["control_purchases"] = int(
    round(control_count)
)

startup_namespace["challenger_purchases"] = int(
    round(challenger_count)
)

assert (
    0 <= startup_namespace["control_purchases"]
    <= startup_namespace["control_users"]
)

assert (
    0 <= startup_namespace["challenger_purchases"]
    <= startup_namespace["challenger_users"]
)

print(
    "[RESTORED] Control purchases:",
    startup_namespace["control_purchases"]
)

print(
    "[RESTORED] Challenger purchases:",
    startup_namespace["challenger_purchases"]
)

# --------------------------------------------------
# 5. Inspect existing approval state structure
# --------------------------------------------------

print("\nAPPROVAL STATE DISCOVERY")
print("=" * 60)

approval_variables = [
    "approval_lock",
    "approval_status",
    "audit_log"
]

for name in approval_variables:

    if name in globals():

        obj = globals()[name]

        print(f"[AVAILABLE] {name}")
        print("  Type:", type(obj).__name__)

        if isinstance(obj, dict):

            print("  Keys:", list(obj.keys()))

        elif isinstance(obj, list):

            print("  Records:", len(obj))

        elif isinstance(obj, (bool, str, int)):

            print("  Value:", obj)

    else:

        print(f"[MISSING] {name}")

# --------------------------------------------------
# 6. Inspect approval-related function definitions
# --------------------------------------------------

print("\nAPPROVAL FUNCTION STRUCTURE")
print("=" * 60)

approval_functions = [
    "review_recommendation",
    "request_production_rollout",
    "approve_action",
    "reject_action",
    "refresh_audit"
]

function_tree = ast.parse(function_source)

for node in function_tree.body:

    if isinstance(node, ast.FunctionDef):

        if node.name not in approval_functions:

            continue

        print("\nFUNCTION:", node.name)

        referenced_names = sorted({
            child.id

            for child in ast.walk(node)

            if isinstance(child, ast.Name)

            and child.id in approval_variables
        })

        print(
            "Approval dependencies:",
            referenced_names
        )

# --------------------------------------------------
# 7. Prepare safe audit history
# --------------------------------------------------

startup_namespace["audit_log"] = (
    startup_namespace["audit_df"]
    .to_dict(orient="records")
)

print("\n[RESTORED] Audit records:")

print(
    len(startup_namespace["audit_log"])
)

# --------------------------------------------------
# 8. Check remaining dependencies
# --------------------------------------------------

remaining_dependencies = find_missing_globals(
    startup_namespace,
    function_source
)

print("\nREMAINING DEPENDENCIES")
print("=" * 60)

if remaining_dependencies:

    for name in remaining_dependencies:

        print("[PENDING]", name)

else:

    print("No unresolved globals detected.")

# --------------------------------------------------
# 9. Final dependency resolution report
# --------------------------------------------------

print("\nRUNTIME DEPENDENCY SUMMARY")
print("=" * 60)

print(
    "Initial unresolved dependencies:",
    len(missing_globals)
)

print(
    "Remaining unresolved dependencies:",
    len(remaining_dependencies)
)

print("Gemini client: INITIALIZED")
print("Flagsmith SDK: INITIALIZED")
print("Purchase metrics: RESTORED")
print("Audit history: RESTORED")

print("\nDEPENDENCY RESOLUTION STAGE COMPLETED!")
print("=" * 60)

print("Approval state compatibility: Pending review")
print("Dashboard reconstruction: Pending")
print("Production rollout authorization: Blocked")
print("No approval functions executed.")
print("No explicit event ingestion requested.")
print("No feature publication or rollback requested.")
print("No Gradio application launched.")


# ==========================================================
# 03_safe_governance
# ==========================================================


# ==================================================
# FLAGPILOT AI - SAFE GOVERNANCE INITIALIZATION
# ==================================================

import threading
import ast
import copy

print("FLAGPILOT AI - SAFE GOVERNANCE INITIALIZATION")
print("=" * 60)

GOVERNANCE_INITIALIZATION_COMPLETE = False

# --------------------------------------------------
# 1. Verify startup prerequisites
# --------------------------------------------------

assert STARTUP_PREPARATION_COMPLETE is True
assert isinstance(startup_namespace, dict)

assert startup_namespace.get("ai_client") is not None
assert startup_namespace.get("flagsmith") is not None

assert isinstance(
    startup_namespace["audit_log"],
    list
)

print("Startup prerequisites: VERIFIED")

# --------------------------------------------------
# 2. Restore approval state safely
# --------------------------------------------------

startup_namespace["approval_lock"] = threading.Lock()

startup_namespace["approval_status"] = "Pending Review"

startup_namespace["audit_log"] = copy.deepcopy(
    startup_namespace["audit_log"]
)

startup_namespace["recommendation"] = copy.deepcopy(
    startup_namespace["recommendation"]
)

startup_namespace["recommendation"]["Status"] = (
    "Pending Review"
)

startup_namespace["recommendation"][
    "Human Approval Required"
] = True

startup_namespace["recommendation"][
    "Production Rollout Allowed"
] = False

print("\nAPPROVAL STATE RESTORATION")
print("=" * 60)

print("[RESTORED] approval_lock")
print("[RESTORED] approval_status: Pending Review")

print(
    "[RESTORED] Historical audit records:",
    len(startup_namespace["audit_log"])
)

print("Previous approvals automatically reused: No")

# --------------------------------------------------
# 3. Configure safe startup policy
# --------------------------------------------------

safe_policy = {
    "SAFE_STARTUP_MODE": True,
    "ALLOW_EVENT_INGESTION": False,
    "ALLOW_DRAFT_CREATION": False,
    "ALLOW_FEATURE_MODIFICATION": False,
    "ALLOW_PUBLICATION": False,
    "ALLOW_ROLLBACK": False,
    "ALLOW_PRODUCTION": False
}

startup_namespace.update(safe_policy)

print("\nSAFE EXECUTION POLICY")
print("=" * 60)

for name, value in safe_policy.items():
    print(f"{name}: {value}")

# --------------------------------------------------
# 4. Restrict Flagsmith SDK operations
# --------------------------------------------------

class ReadOnlyFlagsmith:

    __slots__ = ("__client",)

    def __init__(self, client):

        self.__client = client

    def get_environment_flags(self, *args, **kwargs):

        return self.__client.get_environment_flags(
            *args,
            **kwargs
        )

    def track_event(self, *args, **kwargs):

        raise PermissionError(
            "Event ingestion blocked in Safe Startup Mode."
        )

    def __getattr__(self, name):

        raise PermissionError(
            f"Flagsmith operation '{name}' "
            "is not permitted in Safe Startup Mode."
        )


existing_sdk_client = startup_namespace["flagsmith"]

if not isinstance(
    existing_sdk_client,
    ReadOnlyFlagsmith
):

    startup_namespace["flagsmith"] = (
        ReadOnlyFlagsmith(existing_sdk_client)
    )

print("\nFLAGSMITH SDK RESTRICTIONS")
print("=" * 60)

print("Environment flag retrieval: Allowed")
print("Event ingestion: Blocked")
print("Other SDK operations: Blocked")

# --------------------------------------------------
# 5. Enforce production rollout restriction
# --------------------------------------------------

def blocked_production_rollout(*args, **kwargs):

    return (
        "PRODUCTION ROLLOUT BLOCKED.\n\n"
        "FlagPilot AI uses simulated experiment data.\n"
        "Production deployment is not authorized.\n"
        "No feature configuration changes performed."
    )


startup_namespace["request_production_rollout"] = (
    blocked_production_rollout
)

print("\nProduction rollout handler: RESTRICTED")

# --------------------------------------------------
# 6. Review application callback source
# --------------------------------------------------

print("\nAPPLICATION CALLBACK SAFETY CHECK")
print("=" * 60)

blocked_calls = {
    "track_event",
    "post",
    "patch",
    "put",
    "delete",
    "publish",
    "set_feature_state",
    "request",
    "urlopen",
    "exec",
    "eval"
}

callback_findings = []

function_tree = ast.parse(function_source)

for node in function_tree.body:

    if not isinstance(node, ast.FunctionDef):
        continue

    for child in ast.walk(node):

        if isinstance(child, ast.Call):

            if isinstance(child.func, ast.Attribute):

                method = child.func.attr

            elif isinstance(child.func, ast.Name):

                method = child.func.id

            else:

                continue

            if method in blocked_calls:

                callback_findings.append({
                    "function": node.name,
                    "operation": method
                })

if callback_findings:

    for finding in callback_findings:

        print("[REVIEW REQUIRED]", finding)

    raise RuntimeError(
        "Potentially unsafe callback operation detected."
    )

print("Direct prohibited callback screening: PASSED")

# --------------------------------------------------
# 7. Test event ingestion restriction
# --------------------------------------------------

print("\nSECURITY TESTS")
print("=" * 60)

event_ingestion_blocked = False

try:

    startup_namespace["flagsmith"].track_event(
        "safe_startup_security_test"
    )

except PermissionError:

    event_ingestion_blocked = True

assert event_ingestion_blocked is True

print("[PASS] Event ingestion blocked locally")

# Test unauthorized SDK operation

unknown_operation_blocked = False

try:

    getattr(
        startup_namespace["flagsmith"],
        "unauthorized_write_operation"
    )

except PermissionError:

    unknown_operation_blocked = True

assert unknown_operation_blocked is True

print("[PASS] Unauthorized SDK operation blocked")

# Test production rollout restriction

production_test = startup_namespace[
    "request_production_rollout"
]()

assert "BLOCKED" in production_test

print("[PASS] Production rollout blocked")

# Verify approval is not automatically granted

assert startup_namespace["approval_status"] == (
    "Pending Review"
)

print("[PASS] Fresh human review required")

# --------------------------------------------------
# 8. Verify all application dependencies
# --------------------------------------------------

remaining_dependencies = find_missing_globals(
    startup_namespace,
    function_source
)

print("\nFINAL DEPENDENCY CHECK")
print("=" * 60)

if remaining_dependencies:

    for name in remaining_dependencies:

        print("[MISSING]", name)

else:

    print("All function dependencies resolved!")

assert not remaining_dependencies, (
    "Unresolved function dependencies remain."
)

# --------------------------------------------------
# 9. Final governance report
# --------------------------------------------------

GOVERNANCE_INITIALIZATION_COMPLETE = True

print("\nSAFE GOVERNANCE SUMMARY")
print("=" * 60)

print("Approval lock: INITIALIZED")
print("Approval status: Pending Review")

print(
    "Historical audit records:",
    len(startup_namespace["audit_log"])
)

print("Flagsmith SDK access: READ-ONLY WRAPPER")
print("Event ingestion: BLOCKED")
print("Production rollout: BLOCKED")
print("Security tests: 4/4 PASSED")
print("Unresolved function dependencies: 0")

print("\nSAFE GOVERNANCE INITIALIZATION COMPLETED!")
print("=" * 60)

print(
    "Governance Initialization Complete:",
    GOVERNANCE_INITIALIZATION_COMPLETE
)

print("Dashboard reconstruction: Ready")
print("No Gemini API requests performed.")
print("No actual Flagsmith events generated.")
print("No feature configuration changes performed.")
print("No Gradio application launched.")


# ==========================================================
# 04_chart_restoration
# ==========================================================


# ==================================================
# STEP 14A - DASHBOARD CHART RESTORATION
# ==================================================

import matplotlib.pyplot as plt
import numpy as np

print("FLAGPILOT AI - DASHBOARD CHART RESTORATION")
print("=" * 60)

CHART_RESTORATION_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert STARTUP_PREPARATION_COMPLETE is True
assert GOVERNANCE_INITIALIZATION_COMPLETE is True

print("Startup prerequisites: VERIFIED")

# --------------------------------------------------
# 2. Retrieve saved experiment metrics
# --------------------------------------------------

chart_control_rate = float(
    startup_namespace["control_rate"]
) * 100

chart_challenger_rate = float(
    startup_namespace["challenger_rate"]
) * 100

assert 0 <= chart_control_rate <= 100
assert 0 <= chart_challenger_rate <= 100

print("Saved experiment metrics: VERIFIED")

# --------------------------------------------------
# 3. Reconstruct conversion chart
# --------------------------------------------------

variants = [
    "Standard Checkout",
    "Express Checkout"
]

conversion_rates = [
    chart_control_rate,
    chart_challenger_rate
]

fig, ax = plt.subplots(
    figsize=(9, 5)
)

bars = ax.bar(
    variants,
    conversion_rates,
    color=["#64748b", "#10b981"],
    width=0.5
)

ax.set_title(
    "Checkout Experiment - Conversion Comparison",
    fontsize=15,
    fontweight="bold",
    pad=20
)

ax.set_ylabel("Conversion Rate (%)")

ax.set_ylim(
    0,
    max(conversion_rates) * 1.25 + 5
)

ax.grid(
    axis="y",
    alpha=0.2
)

ax.set_axisbelow(True)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

for bar, rate in zip(bars, conversion_rates):

    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.8,
        f"{rate:.2f}%",
        ha="center",
        fontsize=12,
        fontweight="bold"
    )

fig.text(
    0.5,
    0.01,
    "Data source: Simulated experiment data",
    ha="center",
    fontsize=10,
    color="#64748b"
)

fig.tight_layout(
    rect=[0, 0.05, 1, 1]
)

# --------------------------------------------------
# 4. Restore chart into application namespace
# --------------------------------------------------

startup_namespace["fig"] = fig

from matplotlib.figure import Figure

assert isinstance(
    startup_namespace["fig"],
    Figure
)

CHART_RESTORATION_COMPLETE = True

print("\nCHART RESTORATION SUMMARY")
print("=" * 60)

print(
    "Standard Checkout:",
    f"{chart_control_rate:.2f}%"
)

print(
    "Express Checkout:",
    f"{chart_challenger_rate:.2f}%"
)

print("Chart variable: fig")
print("Application namespace: UPDATED")
print("Chart data source: Simulated")

print("\nDASHBOARD CHART RESTORATION SUCCESSFUL!")
print("=" * 60)

print(
    "Chart Restoration Complete:",
    CHART_RESTORATION_COMPLETE
)

print("No experiment data regenerated.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes performed.")

display(fig)
plt.close(fig)


# ==========================================================
# 05_dashboard_dependencies
# ==========================================================


# ==================================================
# STEP 14B - DASHBOARD DEPENDENCY RESTORATION
# ==================================================

import symtable
import builtins
import ast

print("FLAGPILOT AI - DASHBOARD DEPENDENCY RESTORATION")
print("=" * 60)

DASHBOARD_DEPENDENCIES_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert STARTUP_PREPARATION_COMPLETE is True
assert GOVERNANCE_INITIALIZATION_COMPLETE is True
assert CHART_RESTORATION_COMPLETE is True

print("Startup prerequisites: VERIFIED")

# --------------------------------------------------
# 2. Restore AI analyst display content
# --------------------------------------------------

ns = startup_namespace

ns["ai_analysis"] = f"""
## FlagPilot AI - Experiment Assessment

**Data source:** Simulated experiment data

### Experiment Performance

- Total users: {ns['total_users']}
- Standard Checkout users: {ns['control_users']}
- Express Checkout users: {ns['challenger_users']}
- Standard Checkout conversion: {ns['control_rate'] * 100:.2f}%
- Express Checkout conversion: {ns['challenger_rate'] * 100:.2f}%
- Relative lift: {ns['relative_lift']:.2f}%
- Absolute lift: {ns['absolute_lift']:.2f} percentage points
- P-value: {ns['p_value']:.4f}

### Recommendation

**{ns['recommendation']['Recommended Action']}**

{ns['recommendation']['Reason']}

### Governance

- Human approval is required.
- Production rollout is prohibited.
- Results are based on synthetic data.
- No real customer performance is inferred.

*This is a restored rule-based assessment.
A fresh Gemini analysis can be requested separately.*
"""

print("[RESTORED] ai_analysis")
print("AI analyst content: Rule-based startup assessment")
print("No Gemini API request required.")

# --------------------------------------------------
# 3. Inspect complete dashboard source
# --------------------------------------------------

dashboard_source = startup_sources[
    "flagpilot_dashboard.py"
]

symbol_table = symtable.symtable(
    dashboard_source,
    "flagpilot_dashboard.py",
    "exec"
)

available_names = (
    set(startup_namespace)
    | set(dir(builtins))
)

defined_names = {
    symbol.get_name()
    for symbol in symbol_table.get_symbols()
    if symbol.is_assigned()
    or symbol.is_imported()
}

missing_dashboard_variables = set()

def inspect_dashboard_symbols(table):

    for symbol in table.get_symbols():

        name = symbol.get_name()

        if (
            symbol.is_referenced()
            and symbol.is_global()
            and name not in available_names
            and name not in defined_names
        ):

            missing_dashboard_variables.add(name)

    for child in table.get_children():

        inspect_dashboard_symbols(child)

inspect_dashboard_symbols(symbol_table)

# --------------------------------------------------
# 4. Report unresolved dependencies
# --------------------------------------------------

print("\nDASHBOARD DEPENDENCY CHECK")
print("=" * 60)

if missing_dashboard_variables:

    for name in sorted(missing_dashboard_variables):

        print("[MISSING]", name)

else:

    print("No unresolved dashboard variables found.")

    DASHBOARD_DEPENDENCIES_COMPLETE = True

# --------------------------------------------------
# 5. Verify essential dashboard variables
# --------------------------------------------------

required_dashboard_variables = [
    "fig",
    "ai_analysis",
    "experiment_summary",
    "recommendation",
    "audit_df",
    "audit_log",
    "approval_status",
    "management_audit_df"
]

print("\nESSENTIAL DASHBOARD VARIABLES")
print("=" * 60)

for name in required_dashboard_variables:

    available = name in startup_namespace

    status = "PASS" if available else "MISSING"

    print(f"[{status}] {name}")

# --------------------------------------------------
# 6. Final report
# --------------------------------------------------

print("\nDASHBOARD DEPENDENCY SUMMARY")
print("=" * 60)

print("Conversion chart: RESTORED")
print("AI analyst content: RESTORED")

print(
    "Unresolved dashboard variables:",
    len(missing_dashboard_variables)
)

print(
    "Dashboard Dependencies Complete:",
    DASHBOARD_DEPENDENCIES_COMPLETE
)

print("Production rollout: BLOCKED")
print("Event ingestion: BLOCKED")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes performed.")


# ==========================================================
# 06_dashboard_reconstruction
# ==========================================================


# ==================================================
# FLAGPILOT AI - SAFE DASHBOARD RECONSTRUCTION
# ==================================================

import ast
import inspect
import hashlib
import gradio as gr
import pandas as pd

print("FLAGPILOT AI - SAFE DASHBOARD RECONSTRUCTION")
print("=" * 60)

DASHBOARD_RECONSTRUCTION_COMPLETE = False

# --------------------------------------------------
# 1. Verify startup prerequisites
# --------------------------------------------------

assert STARTUP_PREPARATION_COMPLETE is True
assert GOVERNANCE_INITIALIZATION_COMPLETE is True

assert startup_namespace["SAFE_STARTUP_MODE"] is True

assert startup_namespace["ALLOW_EVENT_INGESTION"] is False
assert startup_namespace["ALLOW_PRODUCTION"] is False
assert startup_namespace["ALLOW_PUBLICATION"] is False
assert startup_namespace["ALLOW_ROLLBACK"] is False

assert isinstance(
    startup_namespace["flagsmith"],
    ReadOnlyFlagsmith
)

print("Startup prerequisites: VERIFIED")
print("Safe governance: VERIFIED")

# --------------------------------------------------
# 2. Load saved dashboard source
# --------------------------------------------------

dashboard_path = (
    dashboard_source_dir
    / "flagpilot_dashboard.py"
)

assert dashboard_path.exists()

dashboard_source = dashboard_path.read_text(
    encoding="utf-8"
)

actual_hash = hashlib.sha256(
    dashboard_path.read_bytes()
).hexdigest()

expected_hash = dashboard_manifest["files"][
    "flagpilot_dashboard.py"
]["sha256"]

assert actual_hash == expected_hash

print("Dashboard source integrity: PASSED")

# --------------------------------------------------
# 3. Screen dashboard construction source
# --------------------------------------------------

dashboard_tree = ast.parse(dashboard_source)

blocked_operations = {
    "track_event",
    "post",
    "patch",
    "put",
    "delete",
    "publish",
    "set_feature_state",
    "launch",
    "exec",
    "eval"
}

for node in ast.walk(dashboard_tree):

    if isinstance(node, ast.Call):

        if isinstance(node.func, ast.Attribute):

            operation = node.func.attr

        elif isinstance(node.func, ast.Name):

            operation = node.func.id

        else:

            continue

        assert operation not in blocked_operations, (
            f"Blocked operation detected: {operation}"
        )

print("Direct dashboard operation screening: PASSED")

# --------------------------------------------------
# 4. Prepare dashboard dependencies
# --------------------------------------------------

startup_namespace["gr"] = gr
startup_namespace["pd"] = pd

required_callbacks = [
    "get_dashboard_summary",
    "analyze_experiment_with_ai",
    "ask_flagpilot",
    "approve_action",
    "reject_action",
    "chat_with_flagpilot",
    "refresh_audit",
    "check_flagsmith_connection",
    "request_production_rollout"
]

print("\nDASHBOARD CALLBACK VERIFICATION")
print("=" * 60)

for name in required_callbacks:

    assert callable(
        startup_namespace.get(name)
    ), f"Missing callback: {name}"

    print(f"[PASS] {name}")

# --------------------------------------------------
# 5. Reconstruct Gradio dashboard
# --------------------------------------------------

print("\nRECONSTRUCTING GRADIO DASHBOARD")
print("=" * 60)

# Remove any previously reconstructed app reference

startup_namespace.pop("app", None)

try:

    exec(
        compile(
            dashboard_source,
            str(dashboard_path),
            "exec"
        ),
        startup_namespace
    )

except NameError as error:

    print("Missing dashboard dependency:")
    print(error)

    raise

restored_app = startup_namespace.get("app")

assert isinstance(restored_app, gr.Blocks)

print("Gradio Blocks application reconstructed!")

# --------------------------------------------------
# 6. Verify reconstructed interface
# --------------------------------------------------

restored_config = restored_app.config

restored_components = restored_config.get(
    "components", []
)

restored_handlers = restored_config.get(
    "dependencies", []
)

restored_tabs = []

for component in restored_components:

    if component.get("type") in [
        "tab",
        "tabitem"
    ]:

        label = component.get(
            "props", {}
        ).get(
            "label", "Unnamed tab"
        )

        restored_tabs.append(label)

print("\nRESTORED DASHBOARD TABS")
print("=" * 60)

for label in restored_tabs:

    print("[TAB]", label)

expected_metadata = startup_load_json(
    dashboard_source_dir
    / "dashboard_metadata.json"
)

assert restored_tabs == expected_metadata["tabs"]

assert len(restored_components) == (
    expected_metadata["component_count"]
)

assert len(restored_handlers) == (
    expected_metadata["event_handler_count"]
)

print("\nDashboard structure verification: PASSED")

# --------------------------------------------------
# 7. Test read-only dashboard callbacks
# --------------------------------------------------

print("\nREAD-ONLY CALLBACK TESTS")
print("=" * 60)

dashboard_test_results = {}

# Test dashboard summary

summary_result = startup_namespace[
    "get_dashboard_summary"
]()

assert summary_result is not None

dashboard_test_results[
    "Dashboard summary"
] = True

print("[PASS] Dashboard summary")

# Test recommendation generation

recommendation_result = startup_namespace[
    "generate_recommendation"
]()

assert isinstance(
    recommendation_result,
    dict
)

assert recommendation_result[
    "Production Rollout Allowed"
] is False

dashboard_test_results[
    "Recommendation engine"
] = True

print("[PASS] Recommendation engine")

# Test audit history retrieval

audit_result = startup_namespace[
    "refresh_audit"
]()

assert audit_result is not None

dashboard_test_results[
    "Audit history retrieval"
] = True

print("[PASS] Audit history retrieval")

# Test production rollout restriction

blocked_result = startup_namespace[
    "request_production_rollout"
]()

assert "BLOCKED" in blocked_result

dashboard_test_results[
    "Production rollout restriction"
] = True

print("[PASS] Production rollout restriction")

# --------------------------------------------------
# 8. Verify application state
# --------------------------------------------------

assert startup_namespace["approval_status"] == (
    "Pending Review"
)

assert len(
    startup_namespace["simulation_df"]
) == 100

assert len(
    startup_namespace["management_audit_df"]
) == 5

assert startup_namespace["ALLOW_PRODUCTION"] is False

assert startup_namespace[
    "ALLOW_EVENT_INGESTION"
] is False

assert all(
    dashboard_test_results.values()
)

DASHBOARD_RECONSTRUCTION_COMPLETE = True

# --------------------------------------------------
# 9. Final reconstruction report
# --------------------------------------------------

print("\nDASHBOARD RECONSTRUCTION SUMMARY")
print("=" * 60)

print("Application type:", type(restored_app).__name__)
print("Dashboard tabs:", len(restored_tabs))
print("UI components:", len(restored_components))
print("Event handlers:", len(restored_handlers))

print(
    "Callback tests:",
    sum(dashboard_test_results.values()),
    "/",
    len(dashboard_test_results)
)

print("Simulation users: 100")
print("Management audit events: 5")
print("Approval status: Pending Review")
print("Dashboard structure: VERIFIED")
print("Production rollout: BLOCKED")
print("Event ingestion: BLOCKED")

print("\nSAFE DASHBOARD RECONSTRUCTION COMPLETED!")
print("=" * 60)

print(
    "Dashboard Reconstruction Complete:",
    DASHBOARD_RECONSTRUCTION_COMPLETE
)

print("Gradio application launch: Pending")
print("No Gemini API requests requested.")
print("No approval or rejection actions executed.")
print("No Flagsmith events generated.")
print("No feature configuration changes performed.")


assert DASHBOARD_RECONSTRUCTION_COMPLETE is True

SAFE_STARTUP_COMPLETE = True

print("\n" + "=" * 60)
print("FLAGPILOT AI - CONSOLIDATED STARTUP COMPLETE")
print("=" * 60)
print("Safe Startup Complete:", SAFE_STARTUP_COMPLETE)
print("Dashboard reconstruction: PASSED")
print("Dashboard launch: Pending")

