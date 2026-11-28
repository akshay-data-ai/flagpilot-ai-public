# FlagPilot AI 2.0 - Architecture

## 1. Presentation Layer

The Gradio dashboard contains eight tabs,
69 UI components and 10 event handlers.

It provides experiment visualization, AI analysis,
human review, management evidence, audit filtering
and integration health checks.

## 2. Experiment Intelligence

The application restores a checksum-verified
synthetic experiment snapshot instead of
regenerating experiment data during startup.

Python calculates and formats canonical metrics
for dashboard display and AI prompts.

## 3. AI Reasoning Layer

Gemini receives structured experiment context,
canonical metrics and governance restrictions.

The AI does not possess production deployment
authorization.

Model failures can trigger rule-based fallback
recommendations.

## 4. Flagsmith Integration

The runtime uses a restricted SDK wrapper
for environment flag retrieval.

Event ingestion and management writes are blocked.

Actual historical Development publication and
rollback evidence is restored separately
from synthetic experiment data.

## 5. Governance Layer

Human reviewers can record approval or rejection
of the simulated experiment recommendation.

These decisions do not modify Flagsmith
or authorize production rollout.

Fresh human review is required for a new
review session.

## 6. Persistent Storage

The active approval history is stored under:

    FLAGPILOT_DATA_DIR/governance/
    human_approval_history.json

Storage includes:

- Schema validation.
- SHA-256 record integrity checking.
- Atomic file replacement.
- Runtime locking.

When no active history exists, the bundled
approval snapshot initializes the store.

Existing history is restored rather than
overwritten during normal startup.

## 7. Startup and Integrity

The application verifies source manifests
and experiment snapshot checksums before
reconstructing the dashboard.

The standalone Python entry point does not
require Google Colab.

## 8. Deployment Boundary

Railway hosts the application with a single
replica, persistent storage and password
authentication.

Credentials are supplied through environment
variables.

Browser authentication testing does not
constitute a comprehensive security audit.

## 9. Safety Boundary

The runtime blocks:

- Event ingestion.
- Draft creation.
- Feature modification.
- Publication.
- Rollback.
- Production rollout.

AI recommendations remain advisory.

The historical management workflow is separate
from the hosted application runtime.
