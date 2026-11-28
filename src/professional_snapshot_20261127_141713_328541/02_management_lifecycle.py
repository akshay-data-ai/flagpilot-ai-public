from flagpilot_runtime import display
# ==================================================
# PHASE 9B - MANAGEMENT LIFECYCLE INTEGRATION
# ==================================================

import pandas as pd
import gradio as gr
import html

print("FLAGPILOT AI - MANAGEMENT LIFECYCLE")
print("=" * 60)

PHASE_9B_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert PHASE_9_READY is True

ns = safe_namespace

assert ns["SAFE_STARTUP_MODE"] is True
assert ns["ALLOW_FEATURE_MODIFICATION"] is False
assert ns["ALLOW_PUBLICATION"] is False
assert ns["ALLOW_ROLLBACK"] is False

print("[PASS] Integration prerequisites")

# --------------------------------------------------
# 2. Prepare verified management evidence
# --------------------------------------------------

lifecycle_df = ns["management_audit_df"].copy(
    deep=True
)

required_columns = [
    "event_id",
    "timestamp_utc",
    "action",
    "previous_state",
    "new_state",
    "version_uuid",
    "approval",
    "evidence",
    "status",
    "project",
    "environment",
    "feature"
]

assert all(
    col in lifecycle_df.columns
    for col in required_columns
)

assert lifecycle_df["event_id"].is_unique
assert len(lifecycle_df) == 5

lifecycle_df["timestamp_utc"] = pd.to_datetime(
    lifecycle_df["timestamp_utc"],
    format="mixed",
    utc=True,
    errors="raise"
)

lifecycle_df = lifecycle_df.sort_values(
    "timestamp_utc"
).reset_index(drop=True)

expected_actions = [
    "BASELINE",
    "PUBLISH",
    "ROLLBACK",
    "INDEPENDENT_VERIFICATION",
    "AUDIT_GENERATED"
]

assert lifecycle_df["action"].tolist() == (
    expected_actions
)

assert lifecycle_df["status"].eq(
    "VERIFIED"
).all()

assert lifecycle_df["environment"].eq(
    "Development"
).all()

assert lifecycle_df["feature"].eq(
    "flagpilot_demo_banner"
).all()

print("[PASS] Management evidence schema")
print("[PASS] Lifecycle event sequence")
print("[PASS] Development environment")

# --------------------------------------------------
# 3. Verify historical state transitions
# --------------------------------------------------

baseline = lifecycle_df.loc[
    lifecycle_df["action"] == "BASELINE"
].iloc[0]

publication = lifecycle_df.loc[
    lifecycle_df["action"] == "PUBLISH"
].iloc[0]

rollback = lifecycle_df.loc[
    lifecycle_df["action"] == "ROLLBACK"
].iloc[0]

verification = lifecycle_df.loc[
    lifecycle_df["action"] ==
    "INDEPENDENT_VERIFICATION"
].iloc[0]

assert baseline["new_state"] == "OFF"

assert publication["previous_state"] == "OFF"
assert publication["new_state"] == "ON"

assert rollback["previous_state"] == "ON"
assert rollback["new_state"] == "OFF"

assert verification["new_state"] == "OFF"

assert (
    rollback["version_uuid"]
    == verification["version_uuid"]
)

print("[PASS] Baseline: OFF")
print("[PASS] Publication: OFF -> ON")
print("[PASS] Rollback: ON -> OFF")
print("[PASS] Independent verification: OFF")

# --------------------------------------------------
# 4. Generate lifecycle metrics
# --------------------------------------------------

management_metrics = {
    "project": str(baseline["project"]),
    "environment": str(baseline["environment"]),
    "feature": str(baseline["feature"]),
    "total_events": len(lifecycle_df),
    "verified_events": int(
        lifecycle_df["status"].eq(
            "VERIFIED"
        ).sum()
    ),
    "publications": int(
        lifecycle_df["action"].eq(
            "PUBLISH"
        ).sum()
    ),
    "rollbacks": int(
        lifecycle_df["action"].eq(
            "ROLLBACK"
        ).sum()
    ),
    "final_verified_state": str(
        verification["new_state"]
    ),
    "production_rollout": "BLOCKED",
    "live_management_writes": False
}

print("\nMANAGEMENT LIFECYCLE METRICS")
print("=" * 60)

for key, value in management_metrics.items():
    print(f"{key}: {value}")

# --------------------------------------------------
# 5. Prepare dashboard-friendly table
# --------------------------------------------------

management_display_df = lifecycle_df[
    [
        "event_id",
        "timestamp_utc",
        "action",
        "previous_state",
        "new_state",
        "approval",
        "status"
    ]
].copy()

management_display_df["timestamp_utc"] = (
    management_display_df["timestamp_utc"]
    .dt.strftime("%d %b %Y, %H:%M:%S UTC")
)

management_display_df["previous_state"] = (
    management_display_df["previous_state"]
    .fillna("N/A")
)

management_display_df.columns = [
    "Event ID",
    "Timestamp (UTC)",
    "Action",
    "Previous State",
    "New State",
    "Approval",
    "Status"
]

print("\nMANAGEMENT LIFECYCLE TABLE")
print("=" * 60)

display(management_display_df)

# --------------------------------------------------
# 6. Generate lifecycle timeline
# --------------------------------------------------

def build_management_timeline(dataframe):

    action_titles = {
        "BASELINE": "Baseline captured",
        "PUBLISH": "Human-approved publication",
        "ROLLBACK": "Controlled rollback",
        "INDEPENDENT_VERIFICATION":
            "Independent SDK verification",
        "AUDIT_GENERATED":
            "Audit evidence generated"
    }

    sections = []

    for _, record in dataframe.iterrows():

        event_id = html.escape(
            str(record["event_id"])
        )

        action = html.escape(
            action_titles.get(
                record["action"],
                str(record["action"])
            )
        )

        previous = record["previous_state"]

        previous_state = (
            "N/A"
            if pd.isna(previous)
            else html.escape(str(previous))
        )

        new_state = html.escape(
            str(record["new_state"])
        )

        approval = html.escape(
            str(record["approval"])
        )

        status = html.escape(
            str(record["status"])
        )

        timestamp = record[
            "timestamp_utc"
        ].strftime(
            "%d %b %Y | %H:%M:%S UTC"
        )

        sections.append(
            f"""
            <div style="
                border:1px solid #dbe3ec;
                border-left:4px solid #16a34a;
                border-radius:12px;
                padding:18px;
                margin-bottom:12px;
            ">
                <div style="
                    font-size:12px;
                    color:#64748b;
                ">
                    {event_id} | {timestamp}
                </div>

                <h3>{action}</h3>

                <p>
                    State: <b>{previous_state}</b>
                    &rarr;
                    <b>{new_state}</b>
                </p>

                <p>Approval: {approval}</p>

                <p style="color:#16a34a;">
                    <b>{status}</b>
                </p>
            </div>
            """
        )

    return "".join(sections)


management_timeline_html = (
    build_management_timeline(lifecycle_df)
)

assert len(management_timeline_html) > 0

for event_id in lifecycle_df["event_id"]:
    assert event_id in management_timeline_html

print("\n[PASS] Visual lifecycle timeline")

# --------------------------------------------------
# 7. Generate management summary
# --------------------------------------------------

management_summary_md = f"""
# Management Lifecycle

**Actual Flagsmith Management API evidence**

| Metric | Value |
|---|---|
| Project | {management_metrics["project"]} |
| Environment | {management_metrics["environment"]} |
| Feature | `{management_metrics["feature"]}` |
| Lifecycle events | {management_metrics["total_events"]} |
| Verified events | {management_metrics["verified_events"]}/5 |
| Publications | {management_metrics["publications"]} |
| Rollbacks | {management_metrics["rollbacks"]} |
| Last verified state | **OFF** |
| Production rollout | **BLOCKED** |

### Release lifecycle

**Baseline OFF → Published ON → Rolled back OFF**

Publication and rollback were performed previously
with separate human approvals in Development.

This module displays historical evidence only.
It cannot execute management operations.

The audit evidence was reconstructed from verified
API history and notebook outputs. It is not an
immutable or digitally signed audit log.
"""

# --------------------------------------------------
# 8. Create standalone UI preview
# --------------------------------------------------

with gr.Blocks() as management_preview:

    gr.Markdown(management_summary_md)

    gr.HTML(management_timeline_html)

    gr.Markdown("## Detailed Management Audit")

    gr.Dataframe(
        value=management_display_df,
        interactive=False
    )

    gr.Markdown(
        "🔒 Read-only historical evidence. "
        "Live management operations are disabled."
    )

assert isinstance(management_preview, gr.Blocks)

print("[PASS] Management Lifecycle UI created")

# --------------------------------------------------
# 9. Register integration assets
# --------------------------------------------------

ns["management_lifecycle_df"] = lifecycle_df

ns["management_metrics"] = management_metrics

ns["management_display_df"] = (
    management_display_df
)

ns["management_timeline_html"] = (
    management_timeline_html
)

ns["management_summary_md"] = (
    management_summary_md
)

ns["management_preview"] = management_preview

# --------------------------------------------------
# 10. Final integration summary
# --------------------------------------------------

PHASE_9B_COMPLETE = True

print("\nPHASE 9B INTEGRATION SUMMARY")
print("=" * 60)

print("Management evidence: VERIFIED")
print("Lifecycle sequence: VERIFIED")
print("State transitions: VERIFIED")
print("Management metrics: GENERATED")
print("Audit table: CREATED")
print("Visual timeline: CREATED")
print("Management UI module: CREATED")

print("Total lifecycle events:", len(lifecycle_df))
print("Verified events:", management_metrics[
    "verified_events"
])

print("Last verified feature state: OFF")
print("Live management writes: BLOCKED")

print("\nPHASE 9B - COMPLETED SUCCESSFULLY!")
print("=" * 60)

print("Phase 9B Complete:", PHASE_9B_COMPLETE)

print("Existing dashboard preserved.")
print("No new dashboard launched.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")