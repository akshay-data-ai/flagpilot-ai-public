
# FLAGPILOT AI 2.0 - PROFESSIONAL STARTUP LOADER

import ast
import json
import hashlib

from pathlib import Path


def restore_professional_application(
    base_namespace,
    project_dir
):

    print("FLAGPILOT AI 2.0 - PROFESSIONAL RESTORATION")
    print("=" * 60)

    project_dir = Path(project_dir).resolve()

    assert base_namespace.get(
        "SAFE_STARTUP_COMPLETE"
    ) is True

    ns = base_namespace["startup_namespace"]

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

    # Locate professional snapshot.

    pointer_path = (
        project_dir
        / "config"
        / "latest_professional_snapshot.json"
    )

    pointer = json.loads(
        pointer_path.read_text(encoding="utf-8")
    )

    assert pointer["project"] == "FlagPilot AI"
    assert pointer["application_version"] == "2.0"

    snapshot_dir = (
        project_dir / pointer["relative_path"]
    ).resolve()

    assert snapshot_dir.is_relative_to(
        (project_dir / "src").resolve()
    )

    manifest_path = (
        snapshot_dir / "professional_manifest.json"
    )

    manifest_bytes = manifest_path.read_bytes()

    assert hashlib.sha256(
        manifest_bytes
    ).hexdigest() == pointer["manifest_sha256"]

    manifest = json.loads(manifest_bytes)

    assert manifest["project"] == "FlagPilot AI"
    assert manifest["application_version"] == "2.0"

    assert manifest["production_rollout_allowed"] is False
    assert manifest["management_writes_allowed"] is False
    assert manifest["automatic_public_launch"] is False

    base_startup_path = (
        project_dir
        / "startup"
        / "flagpilot_safe_startup.py"
    )

    assert hashlib.sha256(
        base_startup_path.read_bytes()
    ).hexdigest() == manifest["base_startup_sha256"]

    print("[PASS] Base startup compatibility")
    print("[PASS] Professional snapshot manifest")

    # Verify every saved file.

    verified_sources = {}

    for filename, metadata in manifest["files"].items():

        file_path = (
            snapshot_dir / filename
        ).resolve()

        assert file_path.parent == snapshot_dir

        file_bytes = file_path.read_bytes()

        assert len(file_bytes) == metadata["size_bytes"]

        assert hashlib.sha256(
            file_bytes
        ).hexdigest() == metadata["sha256"]

        verified_sources[filename] = file_bytes

        print(f"[VERIFIED] {filename}")

    # Create dedicated integration namespace.
    # Do not launch the old six-tab dashboard.

    integration_namespace = {
        "__name__": "__main__",
        "safe_namespace": ns,
        "STARTUP_ENVIRONMENT_READY": True,
        "FRESH_RUNTIME_RESTORATION_COMPLETE": True,
        "PHASE_9_READY": True
    }

    # The original readiness cell is diagnostic
    # and requires a launched legacy dashboard.
    # Replace it with direct prerequisite checks.

    required_variables = [
        "df",
        "simulation_df",
        "experiment_summary",
        "recommendation",
        "audit_df",
        "audit_log",
        "approval_status",
        "approval_lock",
        "management_audit_df",
        "flagsmith",
        "ai_client",
        "fig",
        "ai_analysis"
    ]

    for variable in required_variables:
        assert variable in ns, variable

    assert len(ns["simulation_df"]) == 100
    assert len(ns["management_audit_df"]) == 5

    print("[PASS] Integration readiness")

    # Do not replay launch cells.
    # Reconstruct the six integration modules.

    stages = [
        "02_management_lifecycle.py",
        "03_unified_audit.py",
        "04_persistent_approval_storage.py",
        "05_persistent_approval_callbacks.py",
        "06_enhanced_ai_analyst.py",
        "07_professional_dashboard.py"
    ]

    # Validate the persistent approval history exists.
    # Avoid silently starting with missing records.

    approval_store = (
        __import__("flagpilot_runtime").data_directory()
        / "governance"
        / "human_approval_history.json"
    )

    assert approval_store.is_file(), (
        "Persistent approval store is missing."
    )

    for filename in stages:

        source = verified_sources[filename].decode(
            "utf-8"
        )

        ast.parse(source)

        print("\nRESTORING:", filename)

        exec(
            compile(
                source,
                filename,
                "exec"
            ),
            integration_namespace
        )

    assert integration_namespace[
        "PHASE_9F_COMPLETE"
    ] is True

    # Restore final polished CSS.

    final_css = verified_sources[
        "flagpilot_styles.css"
    ].decode("utf-8")

    ns["FINAL_FLAGPILOT_CSS"] = final_css

    professional_app = ns["professional_app"]

    config = professional_app.config

    tabs = [
        component
        for component in config.get("components", [])
        if component.get("type") in ["tab", "tabitem"]
    ]

    assert len(tabs) == manifest["tab_count"] == 8

    assert len(
        config.get("components", [])
    ) == manifest["component_count"]

    assert len(
        config.get("dependencies", [])
    ) == manifest["event_handler_count"]

    # Verify persistent audit history.

    records = ns["load_approval_records"](
        approval_store
    )

    assert len(records) >= manifest[
        "human_review_records"
    ]

    assert ns["audit_log"] == records

    assert ns["approval_status"] == "Pending Review"

    assert len(
        ns["filter_unified_audit"]("All Events")
    ) == len(records) + 5

    for restriction in restrictions:
        assert ns[restriction] is False

    print("\nPROFESSIONAL RESTORATION SUMMARY")
    print("=" * 60)

    print("Application version: 2.0")
    print("Dashboard tabs:", len(tabs))
    print("UI components:", len(config["components"]))
    print("Event handlers:", len(config["dependencies"]))
    print("Persistent human reviews:", len(records))
    print("Management events: 5")
    print("Total audit records:", len(records) + 5)
    print("Current review status: Pending Review")
    print("Polished CSS: RESTORED")
    print("Production rollout: BLOCKED")
    print("Management writes: BLOCKED")
    print("Professional dashboard launch: Pending")

    return {
        "complete": True,
        "app": professional_app,
        "namespace": ns,
        "integration_namespace": integration_namespace,
        "css": final_css,
        "manifest": manifest
    }
