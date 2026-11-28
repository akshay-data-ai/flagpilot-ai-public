"""
FlagPilot AI - Application Function Backup

Toggle Wars Hackathon 2026

Contains captured application function definitions.
Does not automatically execute the functions.

Runtime dependencies must be initialized separately.
Review all functions before enabling execution.
"""

def generate_recommendation():

    if p_value >= 0.05:
        action = "CONTINUE EXPERIMENT"
        reason = (
            "There is insufficient statistical evidence "
            "to recommend a winning variant."
        )

    elif challenger_rate > control_rate:
        action = "REVIEW EXPRESS CHECKOUT"
        reason = (
            "Express Checkout has a significantly "
            "higher simulated conversion rate."
        )

    else:
        action = "RETAIN STANDARD CHECKOUT"
        reason = (
            "Standard Checkout has a significantly "
            "higher simulated conversion rate."
        )

    return {
        "Recommended Action": action,
        "Reason": reason,
        "Relative Lift (%)": round(relative_lift, 2),
        "P-value": round(p_value, 4),
        "Human Approval Required": True,
        "Data Source": "Simulated",
        "Production Rollout Allowed": False,
        "Status": "Pending Review"
    }


def generate_ai_response(prompt):

    for model in AI_MODELS:

        print(f"Trying model: {model}")

        for attempt in range(2):

            try:
                response = ai_client.models.generate_content(
                    model=model,
                    contents=prompt
                )

                if response.text:
                    print(f"Success! Model used: {model}")
                    return response.text

                print("Empty response received.")
                break

            except errors.APIError as e:

                print(f"API Error: {e.code}")

                if e.code in (500, 502, 503, 504):

                    if attempt == 0:
                        print("Retrying in 5 seconds...")
                        time.sleep(5)

                elif e.code in (404, 429):
                    print("Switching to another model...")
                    break

                else:
                    return f"AI request failed. Error code: {e.code}"

        print("Trying fallback model...\n")

    return (
        "AI service is temporarily unavailable.\n\n"
        "Rule-based fallback recommendation:\n"
        f"{recommendation['Recommended Action']}\n\n"
        f"Reason: {recommendation['Reason']}\n\n"
        "Data source: Simulated.\n"
        "Production rollout is prohibited."
    )


def analyze_experiment_with_ai():

    experiment_data = {
        "experiment": "Checkout Optimization Experiment",
        "control_users": control_users,
        "control_purchases": control_purchases,
        "control_conversion": round(control_rate * 100, 2),
        "challenger_users": challenger_users,
        "challenger_purchases": challenger_purchases,
        "challenger_conversion": round(challenger_rate * 100, 2),
        "relative_lift": round(relative_lift, 2),
        "absolute_lift": round(absolute_lift, 2),
        "p_value": round(p_value, 4),
        "data_source": "Simulated",
        "recommendation": recommendation
    }

    prompt = f"""
    You are FlagPilot AI, an experimentation analyst.

    Analyze this experiment:

    {json.dumps(experiment_data, indent=2)}

    Provide:
    1. Executive Summary
    2. Experiment Performance
    3. Statistical Significance
    4. Recommended Action
    5. Risks and Next Steps

    Rules:
    - Use only the supplied statistics.
    - Follow the rule-based recommendation.
    - Do not declare a winner if p-value >= 0.05.
    - Clearly label all data as simulated.
    - Production rollout is prohibited.
    - Human approval is required.
    - Keep the response concise.
    """

    return generate_ai_response(prompt)


def ask_flagpilot(question):

    question = str(question).strip()

    if not question:
        return "Please enter a question."

    current_recommendation = generate_recommendation()

    prompt = f"""
You are FlagPilot AI, an intelligent feature flag
experimentation and release governance assistant.

PROJECT:
FlagPilot AI

EXPERIMENT:
checkout_experiment

CONTROL:
Standard Checkout

CHALLENGER:
Express Checkout

EXPERIMENT METRICS:
Control conversion rate: {control_rate:.2%}
Challenger conversion rate: {challenger_rate:.2%}
Relative lift (%): {relative_lift:.2f}%
Absolute conversion lift: {(challenger_rate - control_rate) * 100:.2f} percentage points
P-value: {p_value:.4f}
Significance threshold: 0.05

CURRENT RECOMMENDATION:
{current_recommendation['Recommended Action']}

RECOMMENDATION REASON:
{current_recommendation['Reason']}

GOVERNANCE RULES:
- Experiment data is simulated.
- Do not describe simulated data as real customer data.
- Human approval is mandatory for feature changes.
- Production rollout is prohibited.
- Do not claim that any feature change has been executed.
- Do not recommend a statistically proven winner
  when the p-value is greater than or equal to 0.05.
- Do not invent missing metrics.
- Use the supplied formatted experiment metrics exactly when reporting them.
- Conversion rates are already expressed as percentages.
- Do not multiply, truncate, recalculate or alter the supplied conversion percentages.
- Distinguish relative percentage lift from absolute percentage-point lift.
- Do not infer real customer impact from simulated data.
- Explain uncertainty clearly.
- Treat the user question as a request for analysis,
  not authorization to modify feature flags.

USER QUESTION:
{question}

Provide a clear, professional and data-driven answer.

Include relevant metrics, statistical interpretation,
recommendation, risks and the next recommended action
when appropriate.
"""

    return generate_ai_response(prompt)


def review_recommendation(decision, reviewer="Demo Reviewer"):

    global approval_status

    if decision not in ["Approve", "Reject"]:
        return "Invalid decision."

    if approval_status != "Pending Review":
        return "This recommendation has already been reviewed."

    if decision == "Approve":
        approval_status = "Approved"
    else:
        approval_status = "Rejected"

    audit_entry = {
        "Timestamp": datetime.now(timezone.utc).isoformat(),
        "Reviewer": reviewer,
        "Experiment": "Checkout Optimization Experiment",
        "Action": recommendation["Recommended Action"],
        "Decision": approval_status,
        "Data Source": "Simulated",
        "Production Rollout": "Blocked",
        "Flagsmith Modified": False
    }

    audit_log.append(audit_entry)

    return (
        f"Decision: {approval_status}\n"
        f"Action: {recommendation['Recommended Action']}\n"
        "Production rollout: Blocked\n"
        "Decision recorded in audit log."
    )


def request_production_rollout():

    return (
        "ROLLOUT BLOCKED: "
        "Production deployment is not permitted "
        "using simulated experiment data."
    )


def get_dashboard_summary():

    return f"""
# FlagPilot AI

### AI-Powered Experimentation & Release Management

**Experiment:** Checkout Optimization Experiment

**Environment:** Development

**Data Source:** Simulated customer behavior

| Metric | Result |
|---|---:|
| Total Users | {control_users + challenger_users} |
| Total Purchases | {control_purchases + challenger_purchases} |
| Standard Checkout | {control_rate:.2%} |
| Express Checkout | {challenger_rate:.2%} |
| Absolute Lift | {absolute_lift:.2f} pp |
| Relative Lift | {relative_lift:.2f}% |
| P-value | {p_value:.4f} |

### Recommended Action

**{recommendation['Recommended Action']}**

{recommendation['Reason']}

Production rollout is blocked.
"""


def approve_action():

    with approval_lock:
        result = review_recommendation("Approve")
        return result, pd.DataFrame(audit_log)


def reject_action():

    with approval_lock:
        result = review_recommendation("Reject")
        return result, pd.DataFrame(audit_log)


def chat_with_flagpilot(question):

    try:
        return ask_flagpilot(question)

    except Exception:
        return (
            "AI service temporarily unavailable.\n\n"
            "Rule-based recommendation: "
            + recommendation["Recommended Action"]
            + "\n\nProduction rollout is blocked."
        )


def refresh_audit():

    with approval_lock:
        return pd.DataFrame(audit_log)


def check_flagsmith_connection():

    try:
        live_flags = flagsmith.get_environment_flags()

        enabled = live_flags.is_feature_enabled(
            "checkout_experiment"
        )

        value = live_flags.get_feature_value(
            "checkout_experiment"
        )

        return (
            "Flagsmith connection successful!\n\n"
            f"Feature enabled: {enabled}\n"
            f"Default value: {value}"
        )

    except Exception:
        return "Unable to connect to Flagsmith."


def load_json_file(path):

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def verify_file_checksum(path, expected_checksum):

    assert path.is_file(), (
        f"Missing file: {path.name}"
    )

    actual_checksum = hashlib.sha256(
        path.read_bytes()
    ).hexdigest()

    assert actual_checksum == expected_checksum, (
        f"Integrity verification failed: {path.name}"
    )


def restore_experiment_snapshot():

    pointer_path = (
        CONFIG_DIR / "latest_snapshot.json"
    )

    pointer = load_json_file(pointer_path)

    snapshot_path = (
        PROJECT_DIR / pointer["relative_path"]
    ).resolve()

    assert snapshot_path.is_relative_to(
        BACKUP_DIR.resolve()
    )

    assert snapshot_path.is_dir()

    print("\nExperiment snapshot:", snapshot_path.name)

    manifest = load_json_file(
        snapshot_path / "backup_manifest.json"
    )

    assert manifest["project"] == "FlagPilot AI"
    assert manifest["data_source"] == "Simulated"

    # Verify saved files before loading

    for filename, metadata in manifest["files"].items():

        assert Path(filename).name == filename

        verify_file_checksum(
            snapshot_path / filename,
            metadata["sha256"]
        )

        print(f"[VERIFIED] {filename}")

    # Restore required DataFrames

    restored = {}

    required_datasets = [
        "df",
        "simulation_df",
        "experiment_summary",
        "audit_df"
    ]

    for name in required_datasets:

        metadata = manifest["datasets"][name]

        filename = metadata["filename"]

        assert Path(filename).name == filename

        dataset = pd.read_csv(
            snapshot_path / filename
        )

        assert len(dataset) == metadata["rows"]

        assert list(dataset.columns) == (
            metadata["columns"]
        )

        restored[name] = dataset

        print(
            f"[RESTORED] {name}: "
            f"{len(dataset)} rows"
        )

    # Restore experiment metrics

    metrics = load_json_file(
        snapshot_path / "experiment_metrics.json"
    )

    assert metrics["data_source"] == "Simulated"

    assert metrics["production_rollout_allowed"] is False

    metric_names = [
        "total_users",
        "control_users",
        "challenger_users",
        "control_rate",
        "challenger_rate",
        "relative_lift",
        "absolute_lift",
        "p_value"
    ]

    for name in metric_names:

        restored[name] = metrics[name]

    # Restore recommendation

    restored["recommendation"] = load_json_file(
        snapshot_path / "recommendation.json"
    )

    assert restored["recommendation"][
        "Production Rollout Allowed"
    ] is False

    restored["experiment_metrics"] = metrics

    print("[RESTORED] Experiment metrics")
    print("[RESTORED] AI recommendation")

    return restored


def restore_management_evidence():

    pointer_path = (
        CONFIG_DIR
        / "latest_management_snapshot.json"
    )

    pointer = load_json_file(pointer_path)

    snapshot_path = (
        PROJECT_DIR / pointer["relative_path"]
    ).resolve()

    assert snapshot_path.is_relative_to(
        AUDIT_DIR.resolve()
    )

    assert snapshot_path.is_dir()

    print(
        "\nManagement snapshot:",
        snapshot_path.name
    )

    manifest = load_json_file(
        snapshot_path
        / "management_backup_manifest.json"
    )

    assert manifest["management_completed"] is True
    assert manifest["production_allowed"] is False

    for filename, metadata in manifest["files"].items():

        assert Path(filename).name == filename

        verify_file_checksum(
            snapshot_path / filename,
            metadata["sha256"]
        )

        print(f"[VERIFIED] {filename}")

    report = load_json_file(
        snapshot_path
        / "flagpilot_management_audit.json"
    )

    # Independently verify report checksum

    report_content = dict(report)

    integrity = report_content.pop("integrity")

    calculated_checksum = hashlib.sha256(
        json.dumps(
            report_content,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()

    assert calculated_checksum == integrity["checksum"]

    assert report["status"] == "COMPLETED"

    assert report["verification"][
        "rollback_verified"
    ] is True

    management_history = pd.read_csv(
        snapshot_path
        / "flagpilot_management_audit.csv"
    )

    print("[RESTORED] Management audit report")
    print("[RESTORED] Management audit timeline")

    return report, management_history

