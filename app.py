
# ==================================================
# FLAGPILOT AI 2.0
# Intelligent Feature Experimentation
# and Release Governance
# ==================================================

import os
import json
import hashlib
import shutil

from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")

os.environ.setdefault(
    "GRADIO_ANALYTICS_ENABLED",
    "False"
)

import gradio as gr

from flagpilot_runtime import (
    project_directory,
    data_directory,
    display,
    Markdown
)


def require(condition, message):

    if not condition:
        raise RuntimeError(message)


def read_json(path):

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def verify_file(path, expected_checksum):

    content = path.read_bytes()

    require(
        hashlib.sha256(content).hexdigest()
        == expected_checksum,
        "Integrity verification failed: "
        + path.name
    )

    return content


def configure_storage(root, data_root):

    require(
        root != data_root,
        "A separate data directory is required."
    )

    governance_directory = (
        data_root / "governance"
    )

    governance_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    active_store = (
        governance_directory
        / "human_approval_history.json"
    )

    bundled_store = (
        root
        / "governance"
        / "human_approval_history.json"
    )

    if not active_store.exists():

        require(
            bundled_store.is_file(),
            "Bundled approval history is missing."
        )

        temporary_store = (
            active_store.with_suffix(".tmp")
        )

        shutil.copy2(
            bundled_store,
            temporary_store
        )

        os.replace(
            temporary_store,
            active_store
        )

        print(
            "[INITIALIZED] Approval history"
        )

    else:

        print(
            "[RESTORED] Existing approval history"
        )

    return active_store


def build_application():

    root = project_directory()
    data_root = data_directory()

    require(
        root.is_dir(),
        "Project directory unavailable."
    )

    require(
        bool(os.environ.get("FLAGPILOT_DATA_DIR")),
        "FLAGPILOT_DATA_DIR must be configured."
    )

    for secret in [
        "GEMINI_API_KEY",
        "FLAGSMITH_ENVIRONMENT_KEY"
    ]:

        require(
            bool(os.environ.get(secret)),
            "Required environment secret missing: "
            + secret
        )

    approval_store = configure_storage(
        root,
        data_root
    )

    # ----------------------------------------------
    # Verify base startup
    # ----------------------------------------------

    startup_dir = root / "startup"

    base_path = (
        startup_dir / "flagpilot_safe_startup.py"
    )

    base_manifest = read_json(
        startup_dir / "startup_manifest.json"
    )

    base_bytes = verify_file(
        base_path,
        base_manifest["sha256"]
    )

    for restriction in [

        "automatic_public_launch",
        "event_ingestion_included",
        "management_publication_included",
        "management_rollback_included"

    ]:

        require(
            base_manifest[restriction] is False,
            "Unsafe startup configuration."
        )

    base_namespace = {
        "__name__": "__main__",
        "__file__": str(base_path),
        "display": display,
        "Markdown": Markdown
    }

    exec(
        compile(
            base_bytes,
            str(base_path),
            "exec"
        ),
        base_namespace
    )

    require(
        base_namespace["SAFE_STARTUP_COMPLETE"]
        is True,
        "Base startup failed."
    )

    # ----------------------------------------------
    # Restore professional application
    # ----------------------------------------------

    loader_path = (
        startup_dir
        / "flagpilot_professional_loader.py"
    )

    loader_manifest = read_json(
        startup_dir
        / "professional_loader_manifest.json"
    )

    loader_bytes = verify_file(
        loader_path,
        loader_manifest["sha256"]
    )

    for restriction in [

        "automatic_public_launch",
        "management_writes_allowed",
        "production_rollout_allowed"

    ]:

        require(
            loader_manifest[restriction] is False,
            "Unsafe loader configuration."
        )

    loader_namespace = {
        "__name__": "flagpilot_professional_loader"
    }

    exec(
        compile(
            loader_bytes,
            str(loader_path),
            "exec"
        ),
        loader_namespace
    )

    result = loader_namespace[
        "restore_professional_application"
    ](
        base_namespace=base_namespace,
        project_dir=root
    )

    require(
        result["complete"] is True,
        "Professional restoration failed."
    )

    ns = result["namespace"]
    app = result["app"]

    # ----------------------------------------------
    # Verify storage and governance
    # ----------------------------------------------

    require(
        Path(ns["APPROVAL_STORE"]).resolve()
        == approval_store.resolve(),
        "Persistent storage path mismatch."
    )

    require(
        ns["SAFE_STARTUP_MODE"] is True,
        "Safe mode is required."
    )

    for restriction in [

        "ALLOW_EVENT_INGESTION",
        "ALLOW_DRAFT_CREATION",
        "ALLOW_FEATURE_MODIFICATION",
        "ALLOW_PUBLICATION",
        "ALLOW_ROLLBACK",
        "ALLOW_PRODUCTION"

    ]:

        require(
            ns[restriction] is False,
            "Unsafe governance configuration."
        )

    require(
        "BLOCKED" in ns[
            "request_production_rollout"
        ](),
        "Production rollout must remain blocked."
    )

    # ----------------------------------------------
    # Verify dashboard structure
    # ----------------------------------------------

    config = app.config

    components = config.get(
        "components", []
    )

    handlers = config.get(
        "dependencies", []
    )

    tabs = [

        item

        for item in components

        if item.get("type") in [
            "tab",
            "tabitem"
        ]

    ]

    require(
        len(tabs) == 8,
        "Dashboard structure mismatch."
    )

    require(
        len(handlers) == 10,
        "Dashboard callback mismatch."
    )

    require(
        len(ns["simulation_df"]) == 100,
        "Experiment snapshot mismatch."
    )

    records = ns[
        "load_approval_records"
    ](approval_store)

    require(
        all(
            record["Flagsmith Modified"] is False
            and record["Production Rollout"]
            == "Blocked"
            for record in records
        ),
        "Unsafe approval history."
    )

    print("\nFLAGPILOT AI 2.0 - CLOUD READY")
    print("=" * 60)

    print("Dashboard tabs:", len(tabs))
    print("UI components:", len(components))
    print("Event handlers:", len(handlers))

    print(
        "Persistent human reviews:",
        len(records)
    )

    print("Management events: 5")
    print("Safe mode: ENABLED")
    print("Production rollout: BLOCKED")
    print("Management writes: BLOCKED")

    return result


def main():

    username = os.environ.get(
        "FLAGPILOT_USERNAME", ""
    ).strip()

    password = os.environ.get(
        "FLAGPILOT_PASSWORD", ""
    )

    require(
        bool(username),
        "Dashboard username is required."
    )

    require(
        len(password) >= 12,
        "Dashboard password must contain "
        "at least 12 characters."
    )

    result = build_application()

    theme = gr.themes.Soft(
        primary_hue="blue",
        secondary_hue="slate",
        neutral_hue="slate"
    )

    port = int(
        os.environ.get("PORT", "7860")
    )

    result["app"].launch(

        server_name="0.0.0.0",

        server_port=port,

        share=False,

        auth=(username, password),

        theme=theme,

        css=result["css"],

        show_error=False,

        allowed_paths=[],

        blocked_paths=[
            str(project_directory()),
            str(data_directory())
        ]

    )


if __name__ == "__main__":

    main()
