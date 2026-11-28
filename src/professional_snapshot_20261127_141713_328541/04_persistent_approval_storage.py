# ==================================================
# PHASE 9D - PERSISTENT HUMAN APPROVAL STORAGE
# ==================================================

import json
import os
import hashlib
import tempfile
import pandas as pd

from pathlib import Path
from datetime import datetime, timezone

print("FLAGPILOT AI - PERSISTENT HUMAN APPROVALS")
print("=" * 60)

PHASE_9D_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert PHASE_9_READY is True
assert PHASE_9B_COMPLETE is True
assert PHASE_9C_COMPLETE is True

ns = safe_namespace

assert ns["SAFE_STARTUP_MODE"] is True
assert ns["ALLOW_PRODUCTION"] is False
assert ns["ALLOW_FEATURE_MODIFICATION"] is False

print("[PASS] Integration prerequisites")

# --------------------------------------------------
# 2. Create persistent storage directory
# --------------------------------------------------

PROJECT_DIR = Path(
    str(__import__("flagpilot_runtime").data_directory())
)

GOVERNANCE_DIR = PROJECT_DIR / "governance"

GOVERNANCE_DIR.mkdir(
    parents=True,
    exist_ok=True
)

APPROVAL_STORE = (
    GOVERNANCE_DIR / "human_approval_history.json"
)

print("[PASS] Persistent governance directory")

# --------------------------------------------------
# 3. Define required audit schema
# --------------------------------------------------

APPROVAL_COLUMNS = [
    "Timestamp",
    "Reviewer",
    "Experiment",
    "Action",
    "Decision",
    "Data Source",
    "Production Rollout",
    "Flagsmith Modified"
]


def validate_approval_records(records):

    assert isinstance(records, list)

    normalized = []

    for record in records:

        assert isinstance(record, dict)

        assert all(
            column in record
            for column in APPROVAL_COLUMNS
        )

        modified = str(
            record["Flagsmith Modified"]
        ).strip().lower()

        assert modified in ["false", "0", "no"]

        assert record["Production Rollout"] == (
            "Blocked"
        )

        assert record["Data Source"] == "Simulated"

        assert record["Decision"] in [
            "Approved",
            "Rejected"
        ]

        timestamp = pd.to_datetime(
            record["Timestamp"],
            utc=True,
            errors="raise"
        )

        assert not pd.isna(timestamp)

        normalized_record = {
            column: str(record[column])
            for column in APPROVAL_COLUMNS
        }

        normalized_record[
            "Flagsmith Modified"
        ] = False

        normalized.append(normalized_record)

    return normalized


print("[PASS] Approval record validation")

# --------------------------------------------------
# 4. Define integrity checksum
# --------------------------------------------------

def approval_checksum(records):

    canonical = json.dumps(
        records,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )

    return hashlib.sha256(
        canonical.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# 5. Define persistent save function
# --------------------------------------------------

def save_approval_records(records, path):

    validated = validate_approval_records(
        records
    )

    payload = {
        "schema_version": 1,
        "project": "FlagPilot AI",
        "updated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "record_count": len(validated),
        "production_rollout_allowed": False,
        "records": validated,
        "records_sha256": approval_checksum(
            validated
        )
    }

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=".approval_",
            suffix=".tmp",
            delete=False
        ) as temporary_file:

            temporary_path = Path(
                temporary_file.name
            )

            json.dump(
                payload,
                temporary_file,
                indent=2,
                ensure_ascii=False
            )

            temporary_file.flush()

            os.fsync(
                temporary_file.fileno()
            )

        os.replace(
            temporary_path,
            path
        )

    finally:

        if (
            temporary_path is not None
            and temporary_path.exists()
        ):

            temporary_path.unlink()

    return payload


# --------------------------------------------------
# 6. Define persistent load function
# --------------------------------------------------

def load_approval_records(path):

    path = Path(path)

    payload = json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )

    assert payload["schema_version"] == 1

    assert payload["project"] == "FlagPilot AI"

    assert payload[
        "production_rollout_allowed"
    ] is False

    records = validate_approval_records(
        payload["records"]
    )

    assert len(records) == (
        payload["record_count"]
    )

    assert approval_checksum(records) == (
        payload["records_sha256"]
    ), "Approval history integrity check failed."

    return records


print("[PASS] Persistent save and load functions")

# --------------------------------------------------
# 7. Initialize or restore approval history
# --------------------------------------------------

with ns["approval_lock"]:

    current_records = validate_approval_records(
        [
            dict(record)
            for record in ns["audit_log"]
        ]
    )

    if APPROVAL_STORE.exists():

        persistent_records = (
            load_approval_records(
                APPROVAL_STORE
            )
        )

        # Preserve existing persistent records and
        # merge any additional in-memory records.

        merged_records = list(
            persistent_records
        )

        for record in current_records:

            if record not in merged_records:

                merged_records.append(record)

        if merged_records != persistent_records:

            save_approval_records(
                merged_records,
                APPROVAL_STORE
            )

        persistent_records = merged_records

        print("[RESTORED] Existing approval store")

    else:

        save_approval_records(
            current_records,
            APPROVAL_STORE
        )

        persistent_records = (
            load_approval_records(
                APPROVAL_STORE
            )
        )

        print("[CREATED] Persistent approval store")

    # Restore historical decisions, but do not
    # reuse previous approvals as authorization.

    ns["audit_log"] = persistent_records

    ns["audit_df"] = pd.DataFrame(
        persistent_records,
        columns=APPROVAL_COLUMNS
    )

    ns["approval_status"] = "Pending Review"

print("[PASS] Historical approval records preserved")
print("[PASS] Fresh review required")

# --------------------------------------------------
# 8. Test persistence in an isolated temporary folder
# --------------------------------------------------

print("\nPERSISTENCE TESTS")
print("=" * 60)

with tempfile.TemporaryDirectory() as test_dir:

    test_path = (
        Path(test_dir) / "test_approval_history.json"
    )

    test_records = [
        dict(record)
        for record in persistent_records
    ]

    # Save and restore existing records.

    save_approval_records(
        test_records,
        test_path
    )

    restored_test_records = (
        load_approval_records(test_path)
    )

    assert restored_test_records == test_records

    print("[PASS] Save and restore round-trip")

    # Test a sample review in isolated storage only.

    test_review = {
        "Timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "Reviewer": "TEST ONLY",
        "Experiment": (
            "Checkout Optimization Experiment"
        ),
        "Action": "REVIEW EXPRESS CHECKOUT",
        "Decision": "Rejected",
        "Data Source": "Simulated",
        "Production Rollout": "Blocked",
        "Flagsmith Modified": False
    }

    save_approval_records(
        test_records + [test_review],
        test_path
    )

    restored_test_records = (
        load_approval_records(test_path)
    )

    assert len(restored_test_records) == (
        len(test_records) + 1
    )

    print("[PASS] Additional review persistence")

    # Test checksum mismatch detection.

    tampered_payload = json.loads(
        test_path.read_text(
            encoding="utf-8"
        )
    )

    tampered_payload["records"][0][
        "Reviewer"
    ] = "TAMPERED TEST VALUE"

    test_path.write_text(
        json.dumps(tampered_payload),
        encoding="utf-8"
    )

    integrity_rejected = False

    try:

        load_approval_records(test_path)

    except AssertionError:

        integrity_rejected = True

    assert integrity_rejected

    print("[PASS] Checksum mismatch detected")

    # Test rejection of unsafe review records.

    unsafe_record = dict(test_review)

    unsafe_record[
        "Production Rollout"
    ] = "Allowed"

    unsafe_record_rejected = False

    try:

        validate_approval_records(
            [unsafe_record]
        )

    except AssertionError:

        unsafe_record_rejected = True

    assert unsafe_record_rejected

    print("[PASS] Unsafe rollout record rejected")

# --------------------------------------------------
# 9. Verify actual persistent storage
# --------------------------------------------------

verified_records = load_approval_records(
    APPROVAL_STORE
)

assert verified_records == persistent_records

assert all(
    record["Reviewer"] != "TEST ONLY"
    for record in verified_records
)

print("\n[PASS] Actual approval store verified")
print("[PASS] Test records excluded")

# --------------------------------------------------
# 10. Register integration assets
# --------------------------------------------------

ns["APPROVAL_STORE"] = APPROVAL_STORE

ns["APPROVAL_COLUMNS"] = APPROVAL_COLUMNS

ns["validate_approval_records"] = (
    validate_approval_records
)

ns["approval_checksum"] = approval_checksum

ns["save_approval_records"] = (
    save_approval_records
)

ns["load_approval_records"] = (
    load_approval_records
)

ns["PERSISTENT_APPROVAL_STORAGE_READY"] = True

# --------------------------------------------------
# 11. Final summary
# --------------------------------------------------

PHASE_9D_COMPLETE = True

print("\nPHASE 9D STORAGE SUMMARY")
print("=" * 60)

print("Persistent governance directory: READY")
print("Approval storage: READY")
print("Historical records: PRESERVED")
print("Record validation: ENABLED")
print("SHA256 integrity checking: ENABLED")
print("Persistence tests: 4/4 PASSED")
print("Test records: EXCLUDED")

print("\nPersistent approval records:",
      len(verified_records))

print("Current approval status:",
      ns["approval_status"])

print("Production rollout: BLOCKED")

print("\nPERSISTENT STORAGE LOCATION")
print(APPROVAL_STORE)

print("\nPHASE 9D - STORAGE COMPLETED!")
print("=" * 60)

print("Phase 9D Complete:", PHASE_9D_COMPLETE)

print("Dashboard approval callback integration: Pending")
print("No actual test approvals recorded.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")