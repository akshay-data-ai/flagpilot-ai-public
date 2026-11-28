# ==================================================
# PHASE 9D.2 - PERSISTENT APPROVAL CALLBACKS
# ==================================================

import pandas as pd
import tempfile
import threading

from pathlib import Path
from datetime import datetime, timezone

print("FLAGPILOT AI - PERSISTENT APPROVAL CALLBACKS")
print("=" * 60)

PHASE_9D2_COMPLETE = False

# --------------------------------------------------
# 1. Verify prerequisites
# --------------------------------------------------

assert PHASE_9_READY is True
assert PHASE_9B_COMPLETE is True
assert PHASE_9C_COMPLETE is True
assert PHASE_9D_COMPLETE is True

ns = safe_namespace

assert ns["PERSISTENT_APPROVAL_STORAGE_READY"] is True
assert ns["SAFE_STARTUP_MODE"] is True
assert ns["ALLOW_PRODUCTION"] is False
assert ns["ALLOW_FEATURE_MODIFICATION"] is False

print("[PASS] Integration prerequisites")

# --------------------------------------------------
# 2. Define persistent review handler
# --------------------------------------------------

def record_persistent_review(
    decision,
    reviewer,
    namespace,
    storage_path
):

    if decision not in ["Approved", "Rejected"]:

        raise ValueError(
            "Unsupported review decision."
        )

    reviewer = str(reviewer).strip()

    if not reviewer or len(reviewer) > 100:

        raise ValueError(
            "Reviewer must contain 1-100 characters."
        )

    restrictions = [
        "ALLOW_EVENT_INGESTION",
        "ALLOW_DRAFT_CREATION",
        "ALLOW_FEATURE_MODIFICATION",
        "ALLOW_PUBLICATION",
        "ALLOW_ROLLBACK",
        "ALLOW_PRODUCTION"
    ]

    if not namespace["SAFE_STARTUP_MODE"]:

        raise PermissionError(
            "Safe startup mode is required."
        )

    if any(
        namespace[key] is not False
        for key in restrictions
    ):

        raise PermissionError(
            "Unsafe governance configuration."
        )

    with namespace["approval_lock"]:

        # Prevent duplicate decisions in the
        # current review session.

        if namespace["approval_status"] != (
            "Pending Review"
        ):

            return {
                "recorded": False,
                "status": namespace[
                    "approval_status"
                ],
                "message": (
                    "A decision has already been "
                    "recorded for this review session."
                )
            }

        action = str(
            namespace["recommendation"][
                "Recommended Action"
            ]
        )

        new_record = {
            "Timestamp": datetime.now(
                timezone.utc
            ).isoformat(),
            "Reviewer": reviewer,
            "Experiment": (
                "Checkout Optimization Experiment"
            ),
            "Action": action,
            "Decision": decision,
            "Data Source": "Simulated",
            "Production Rollout": "Blocked",
            "Flagsmith Modified": False
        }

        # Read the persistent store before writing.
        # If verification fails, do not approve.

        existing_records = load_approval_records(
            storage_path
        )

        updated_records = existing_records + [
            new_record
        ]

        # Save and verify before changing
        # the in-memory approval status.

        save_approval_records(
            updated_records,
            storage_path
        )

        verified_records = load_approval_records(
            storage_path
        )

        if verified_records != updated_records:

            raise RuntimeError(
                "Approval persistence verification failed."
            )

        namespace["audit_log"] = verified_records

        namespace["audit_df"] = pd.DataFrame(
            verified_records,
            columns=APPROVAL_COLUMNS
        )

        namespace["approval_status"] = decision

        return {
            "recorded": True,
            "status": decision,
            "message": (
                f"Recommendation {decision.lower()}. "
                "Decision saved to persistent storage. "
                "Production rollout remains blocked."
            )
        }


print("[PASS] Persistent review handler created")

# --------------------------------------------------
# 3. Define dashboard callbacks
# --------------------------------------------------

def persistent_review_response(
    decision,
    reviewer="Demo Reviewer"
):

    try:

        result = record_persistent_review(
            decision=decision,
            reviewer=reviewer,
            namespace=ns,
            storage_path=APPROVAL_STORE
        )

        message = result["message"]

    except Exception as error:

        # Do not expose internal paths, credentials
        # or raw exception details in public UI.

        print(
            "Review storage error:",
            type(error).__name__
        )

        message = (
            "Review could not be confirmed. "
            "Check persistent audit storage "
            "before retrying. "
            "Production rollout remains blocked."
        )

    with ns["approval_lock"]:

        current_status = ns["approval_status"]

        current_history = ns["audit_df"].copy(
            deep=True
        )

    return (
        current_status,
        message,
        current_history
    )


def persistent_approve_action(
    reviewer="Demo Reviewer"
):

    return persistent_review_response(
        "Approved",
        reviewer
    )


def persistent_reject_action(
    reviewer="Demo Reviewer"
):

    return persistent_review_response(
        "Rejected",
        reviewer
    )


def persistent_refresh_audit():

    with ns["approval_lock"]:

        records = load_approval_records(
            APPROVAL_STORE
        )

        ns["audit_log"] = records

        ns["audit_df"] = pd.DataFrame(
            records,
            columns=APPROVAL_COLUMNS
        )

        return ns["audit_df"].copy(
            deep=True
        )


print("[PASS] Persistent approve callback")
print("[PASS] Persistent reject callback")
print("[PASS] Persistent audit refresh callback")

# --------------------------------------------------
# 4. Test callbacks using isolated storage
# --------------------------------------------------

print("\nISOLATED CALLBACK TESTS")
print("=" * 60)

original_records = load_approval_records(
    APPROVAL_STORE
)

original_status = ns["approval_status"]

test_count = 0

with tempfile.TemporaryDirectory() as test_dir:

    test_path = (
        Path(test_dir) / "test_reviews.json"
    )

    # Create an isolated test namespace.

    test_ns = {
        "SAFE_STARTUP_MODE": True,
        "ALLOW_EVENT_INGESTION": False,
        "ALLOW_DRAFT_CREATION": False,
        "ALLOW_FEATURE_MODIFICATION": False,
        "ALLOW_PUBLICATION": False,
        "ALLOW_ROLLBACK": False,
        "ALLOW_PRODUCTION": False,
        "approval_lock": threading.Lock(),
        "approval_status": "Pending Review",
        "audit_log": list(original_records),
        "audit_df": pd.DataFrame(
            original_records
        ),
        "recommendation": dict(
            ns["recommendation"]
        )
    }

    save_approval_records(
        original_records,
        test_path
    )

    # TEST 1 - Approval persistence

    approved_result = record_persistent_review(
        "Approved",
        "TEST ONLY",
        test_ns,
        test_path
    )

    assert approved_result["recorded"] is True

    assert test_ns["approval_status"] == (
        "Approved"
    )

    assert len(
        load_approval_records(test_path)
    ) == len(original_records) + 1

    test_count += 1

    print("[PASS] Approval persisted")

    # TEST 2 - Duplicate decision prevention

    duplicate_result = record_persistent_review(
        "Approved",
        "TEST ONLY",
        test_ns,
        test_path
    )

    assert duplicate_result["recorded"] is False

    assert len(
        load_approval_records(test_path)
    ) == len(original_records) + 1

    test_count += 1

    print("[PASS] Duplicate approval prevented")

    # TEST 3 - Rejection persistence in
    # a separate simulated review session.

    test_ns["approval_status"] = "Pending Review"

    rejected_result = record_persistent_review(
        "Rejected",
        "TEST ONLY",
        test_ns,
        test_path
    )

    assert rejected_result["recorded"] is True

    assert test_ns["approval_status"] == (
        "Rejected"
    )

    assert len(
        load_approval_records(test_path)
    ) == len(original_records) + 2

    test_count += 1

    print("[PASS] Rejection persisted")

    # TEST 4 - Memory and storage synchronization

    stored_test_records = load_approval_records(
        test_path
    )

    assert test_ns["audit_log"] == (
        stored_test_records
    )

    assert len(test_ns["audit_df"]) == (
        len(stored_test_records)
    )

    test_count += 1

    print("[PASS] Audit synchronization")

    # TEST 5 - No Flagsmith modification

    assert all(
        record["Flagsmith Modified"] is False
        for record in stored_test_records
    )

    test_count += 1

    print("[PASS] Flagsmith modification blocked")

    # TEST 6 - No production authorization

    assert all(
        record["Production Rollout"] == "Blocked"
        for record in stored_test_records
    )

    test_count += 1

    print("[PASS] Production authorization blocked")

    # TEST 7 - Reject unsafe configuration

    test_ns["approval_status"] = "Pending Review"

    test_ns["ALLOW_PRODUCTION"] = True

    unsafe_configuration_blocked = False

    try:

        record_persistent_review(
            "Approved",
            "TEST ONLY",
            test_ns,
            test_path
        )

    except PermissionError:

        unsafe_configuration_blocked = True

    assert unsafe_configuration_blocked

    assert len(
        load_approval_records(test_path)
    ) == len(original_records) + 2

    test_ns["ALLOW_PRODUCTION"] = False

    test_count += 1

    print("[PASS] Unsafe configuration rejected")

    # TEST 8 - Corrupted storage fails closed

    test_path.write_text(
        '{"invalid": true}',
        encoding="utf-8"
    )

    invalid_storage_blocked = False

    try:

        record_persistent_review(
            "Approved",
            "TEST ONLY",
            test_ns,
            test_path
        )

    except (KeyError, AssertionError, ValueError):

        invalid_storage_blocked = True

    assert invalid_storage_blocked

    assert test_ns["approval_status"] == (
        "Pending Review"
    )

    test_count += 1

    print("[PASS] Invalid storage rejected")

# --------------------------------------------------
# 5. Verify actual approval history is unchanged
# --------------------------------------------------

actual_records = load_approval_records(
    APPROVAL_STORE
)

assert actual_records == original_records

assert ns["approval_status"] == original_status

assert all(
    record["Reviewer"] != "TEST ONLY"
    for record in actual_records
)

print("\n[PASS] Actual approval history preserved")
print("[PASS] Test decisions excluded")

# --------------------------------------------------
# 6. Register new callbacks
# --------------------------------------------------

ns["record_persistent_review"] = (
    record_persistent_review
)

ns["persistent_review_response"] = (
    persistent_review_response
)

ns["persistent_approve_action"] = (
    persistent_approve_action
)

ns["persistent_reject_action"] = (
    persistent_reject_action
)

ns["persistent_refresh_audit"] = (
    persistent_refresh_audit
)

ns["PERSISTENT_APPROVAL_CALLBACKS_READY"] = True

# --------------------------------------------------
# 7. Verify existing audit filters
# --------------------------------------------------

assert len(
    filter_unified_audit("Human Reviews")
) == len(actual_records)

assert len(
    filter_unified_audit("Management Events")
) == 5

print("[PASS] Unified Audit Centre compatibility")

# --------------------------------------------------
# 8. Final summary
# --------------------------------------------------

assert test_count == 8

PHASE_9D2_COMPLETE = True

print("\nPHASE 9D.2 CALLBACK SUMMARY")
print("=" * 60)

print("Persistent approve callback: READY")
print("Persistent reject callback: READY")
print("Persistent audit refresh: READY")
print("Duplicate decision prevention: ENABLED")
print("Audit synchronization: VERIFIED")
print("Callback tests:", f"{test_count}/8 PASSED")

print("Actual approval records:", len(actual_records))
print("Current approval status:", ns["approval_status"])

print("Production rollout: BLOCKED")
print("Flagsmith modification: BLOCKED")
print("Test records: EXCLUDED")

print("\nPHASE 9D.2 - COMPLETED SUCCESSFULLY!")
print("=" * 60)

print("Phase 9D2 Complete:", PHASE_9D2_COMPLETE)

print("New dashboard button binding: Pending")
print("Existing running dashboard preserved.")
print("No actual approval decisions executed.")
print("No Gemini API requests performed.")
print("No Flagsmith events generated.")
print("No feature configuration changes.")