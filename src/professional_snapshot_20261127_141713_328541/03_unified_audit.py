from flagpilot_runtime import display
# ==================================================
# PHASE 9C - UNIFIED AUDIT CENTRE
# ==================================================

import pandas as pd
import gradio as gr

print("FLAGPILOT AI - UNIFIED AUDIT CENTRE")
print("=" * 60)

PHASE_9C_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert PHASE_9_READY is True
assert PHASE_9B_COMPLETE is True

ns = safe_namespace

assert ns["SAFE_STARTUP_MODE"] is True
assert ns["ALLOW_PRODUCTION"] is False
assert ns["ALLOW_FEATURE_MODIFICATION"] is False

print("[PASS] Integration prerequisites")

# --------------------------------------------------
# 2. Define unified audit generator
# --------------------------------------------------

def build_unified_audit(
    management_records,
    approval_records
):

    records = []

    # Actual Flagsmith management evidence

    for _, record in management_records.iterrows():

        changed = record["action"] in [
            "PUBLISH",
            "ROLLBACK"
        ]

        previous = record["previous_state"]

        previous_state = (
            "N/A"
            if pd.isna(previous)
            else str(previous)
        )

        records.append({
            "Event ID": str(record["event_id"]),
            "Timestamp (UTC)": record["timestamp_utc"],
            "Category": "Management",
            "Action": str(record["action"]),
            "Target": str(record["feature"]),
            "Decision / Status": str(record["status"]),
            "Approval": str(record["approval"]),
            "State Transition": (
                f"{previous_state} -> "
                f"{record['new_state']}"
            ),
            "Data Source": "Actual Flagsmith evidence",
            "Environment": str(record["environment"]),
            "Flagsmith Modified": "Yes" if changed else "No",
            "Production Rollout": "Not performed"
        })

    # Human review of experiment recommendations

    for index, record in enumerate(approval_records, 1):

        modified = str(
            record.get("Flagsmith Modified", False)
        ).strip().lower() in ["true", "1", "yes"]

        records.append({
            "Event ID": f"HR-{index:03d}",
            "Timestamp (UTC)": record["Timestamp"],
            "Category": "Human Review",
            "Action": str(record["Action"]),
            "Target": str(record["Experiment"]),
            "Decision / Status": str(record["Decision"]),
            "Approval": str(record["Reviewer"]),
            "State Transition": "Not applicable",
            "Data Source": str(record["Data Source"]),
            "Environment": "Experiment review",
            "Flagsmith Modified": (
                "Yes" if modified else "No"
            ),
            "Production Rollout": str(
                record["Production Rollout"]
            )
        })

    combined = pd.DataFrame(records)

    combined["Timestamp (UTC)"] = pd.to_datetime(
        combined["Timestamp (UTC)"],
        format="mixed",
        utc=True,
        errors="raise"
    )

    combined = combined.sort_values(
        "Timestamp (UTC)",
        ascending=False
    ).reset_index(drop=True)

    return combined


print("[PASS] Unified audit generator created")

# --------------------------------------------------
# 3. Generate unified audit data
# --------------------------------------------------

with ns["approval_lock"]:

    approval_snapshot = [
        dict(record)
        for record in ns["audit_log"]
    ]

unified_audit_df = build_unified_audit(
    ns["management_audit_df"],
    approval_snapshot
)

assert len(unified_audit_df) == (
    len(ns["management_audit_df"])
    + len(approval_snapshot)
)

assert unified_audit_df["Event ID"].is_unique

print("[PASS] Management and approval records merged")
print("[PASS] Unique audit event IDs")
print("[PASS] Chronological sorting")

# --------------------------------------------------
# 4. Verify audit separation
# --------------------------------------------------

management_events = unified_audit_df[
    unified_audit_df["Category"] == "Management"
]

human_events = unified_audit_df[
    unified_audit_df["Category"] == "Human Review"
]

assert len(management_events) == 5

assert management_events["Data Source"].eq(
    "Actual Flagsmith evidence"
).all()

assert human_events["Data Source"].eq(
    "Simulated"
).all()

assert human_events["Flagsmith Modified"].eq(
    "No"
).all()

assert human_events["Production Rollout"].eq(
    "Blocked"
).all()

actual_changes = unified_audit_df[
    unified_audit_df["Flagsmith Modified"] == "Yes"
]

assert len(actual_changes) == 2

assert set(actual_changes["Action"]) == {
    "PUBLISH",
    "ROLLBACK"
}

print("[PASS] Actual and simulated evidence separated")
print("[PASS] Actual configuration changes identified")
print("[PASS] Human reviews did not modify Flagsmith")
print("[PASS] Production rollout remained blocked")

# --------------------------------------------------
# 5. Generate audit metrics
# --------------------------------------------------

audit_metrics = {
    "total_records": len(unified_audit_df),
    "management_events": len(management_events),
    "human_reviews": len(human_events),
    "actual_configuration_changes": len(actual_changes),
    "publications": int(
        management_events["Action"].eq(
            "PUBLISH"
        ).sum()
    ),
    "rollbacks": int(
        management_events["Action"].eq(
            "ROLLBACK"
        ).sum()
    )
}

print("\nUNIFIED AUDIT METRICS")
print("=" * 60)

for key, value in audit_metrics.items():
    print(f"{key}: {value}")

# --------------------------------------------------
# 6. Format audit table
# --------------------------------------------------

def format_unified_audit(dataframe):

    result = dataframe.copy(deep=True)

    result["Timestamp (UTC)"] = (
        result["Timestamp (UTC)"]
        .dt.strftime("%d %b %Y, %H:%M:%S UTC")
    )

    return result


unified_audit_display_df = format_unified_audit(
    unified_audit_df
)

print("\nUNIFIED AUDIT TABLE")
print("=" * 60)

display(unified_audit_display_df)

# --------------------------------------------------
# 7. Create live audit filter
# --------------------------------------------------

def filter_unified_audit(category="All Events"):

    # Read the latest in-memory human approval history.
    # No Flagsmith API request is required.

    with ns["approval_lock"]:

        current_reviews = [
            dict(record)
            for record in ns["audit_log"]
        ]

    current_audit = build_unified_audit(
        ns["management_audit_df"],
        current_reviews
    )

    if category == "Management Events":

        current_audit = current_audit[
            current_audit["Category"] == "Management"
        ]

    elif category == "Human Reviews":

        current_audit = current_audit[
            current_audit["Category"] == "Human Review"
        ]

    elif category == "Configuration Changes":

        current_audit = current_audit[
            current_audit["Flagsmith Modified"] == "Yes"
        ]

    elif category != "All Events":

        raise ValueError("Unknown audit filter")

    return format_unified_audit(
        current_audit.reset_index(drop=True)
    )


# --------------------------------------------------
# 8. Test audit filters
# --------------------------------------------------

print("\nAUDIT FILTER TESTS")
print("=" * 60)

filter_tests = {
    "All Events": len(unified_audit_df),
    "Management Events": 5,
    "Human Reviews": len(approval_snapshot),
    "Configuration Changes": 2
}

for category, expected_count in filter_tests.items():

    filtered_data = filter_unified_audit(category)

    assert len(filtered_data) == expected_count

    print(
        f"[PASS] {category}: "
        f"{len(filtered_data)} records"
    )

# --------------------------------------------------
# 9. Generate audit summary
# --------------------------------------------------

audit_summary_md = """
# Unified Audit Centre

Centralized visibility into experiment review
decisions and actual Flagsmith management operations.

### Evidence categories

- **Human Review:** Review of simulated experiment
  recommendations. No production rollout authorized.
- **Management:** Historical evidence of actual
  Development environment operations.

Use the category filter and Refresh Audit button
to view the available records.

Management evidence is reconstructed from API
history and notebook outputs. This is not an
immutable or digitally signed audit log.

Human review decisions currently update in memory.
Persistent storage will be added in Phase 9D.
"""

# --------------------------------------------------
# 10. Create standalone Audit Centre UI
# --------------------------------------------------

with gr.Blocks() as audit_preview:

    gr.Markdown(audit_summary_md)

    with gr.Row():

        audit_category = gr.Dropdown(
            choices=[
                "All Events",
                "Management Events",
                "Human Reviews",
                "Configuration Changes"
            ],
            value="All Events",
            label="Audit category",
            interactive=True
        )

        audit_refresh_button = gr.Button(
            "Refresh Audit"
        )

    audit_table = gr.Dataframe(
        value=unified_audit_display_df,
        label="Unified audit history",
        interactive=False
    )

    audit_category.change(
        fn=filter_unified_audit,
        inputs=audit_category,
        outputs=audit_table,
        api_name=False
    )

    audit_refresh_button.click(
        fn=filter_unified_audit,
        inputs=audit_category,
        outputs=audit_table,
        api_name=False
    )

    gr.Markdown(
        "🔒 Read-only audit interface. "
        "Production rollout remains blocked."
    )

assert isinstance(audit_preview, gr.Blocks)

print("\n[PASS] Unified Audit Centre UI created")

# --------------------------------------------------
# 11. Register integration assets
# --------------------------------------------------

ns["build_unified_audit"] = build_unified_audit

ns["format_unified_audit"] = format_unified_audit

ns["filter_unified_audit"] = filter_unified_audit

ns["unified_audit_df"] = unified_audit_df

ns["unified_audit_display_df"] = (
    unified_audit_display_df
)

ns["audit_metrics"] = audit_metrics

ns["audit_summary_md"] = audit_summary_md

ns["audit_preview"] = audit_preview

# --------------------------------------------------
# 12. Final integration summary
# --------------------------------------------------

PHASE_9C_COMPLETE = True

print("\nPHASE 9C INTEGRATION SUMMARY")
print("=" * 60)

print("Unified audit generator: CREATED")
print("Management evidence: INTEGRATED")
print("Human approval history: INTEGRATED")
print("Actual and simulated data: SEPARATED")
print("Chronological audit table: CREATED")
print("Audit filters: 4/4 PASSED")
print("Refresh callback: REGISTERED")
print("Audit Centre UI: CREATED")

print("\nTotal audit records:", len(unified_audit_df))
print("Management events:", len(management_events))
print("Human reviews:", len(human_events))
print("Actual feature changes:", len(actual_changes))

print("\nPHASE 9C - COMPLETED SUCCESSFULLY!")
print("=" * 60)

print("Phase 9C Complete:", PHASE_9C_COMPLETE)

print("Existing dashboard preserved.")
print("No new dashboard launched.")
print("No approval decisions executed.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")