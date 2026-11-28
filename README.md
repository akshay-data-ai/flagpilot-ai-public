# FlagPilot AI 2.0

### Intelligent Feature Experimentation & Release Governance

**AI-powered insights. Human-controlled decisions.
Safer feature releases.**

Built for Toggle Wars Hackathon 2026.

## Overview

FlagPilot AI helps product and engineering teams
interpret feature experiments, assess release risks,
record human decisions and review feature-management
history through a unified dashboard.

The application separates AI-generated recommendations
from feature execution and production authorization.

## The Problem

Feature experimentation produces valuable data,
but release decisions require statistical interpretation,
risk assessment, human accountability and traceability.

FlagPilot AI combines these capabilities within
a single decision-support platform.

## Live Application

https://flagpilot-ai-production.up.railway.app

The hosted dashboard is password-protected.

Authorized reviewer credentials must be provided
separately through a private channel.

The corrected v2.0 release was deployed successfully on Railway
on 29 November 2026 (IST). All eight hosted dashboard modules
passed targeted regression checks. The public package contains
the same corrected application code with sanitized historical evidence.

## Core Capabilities

| Module | Purpose |
|---|---|
| Executive Overview | Experiment KPIs and conversion comparisons |
| Experiment Intelligence | Structured metrics and statistical assessment |
| AI Analyst | Gemini-powered experiment analysis |
| AI Assistant | Natural-language experiment enquiries |
| Release Governance | Persistent approval and rejection records |
| Management Lifecycle | Historical publication and rollback evidence |
| Audit Centre | Unified management and human review history |
| System Health | Integration readiness and live Flagsmith checks |

## Experiment Demonstration

The dashboard uses a frozen synthetic dataset
containing 100 simulated users.

| Metric | Standard Checkout | Express Checkout |
|---|---:|---:|
| Users | 43 | 57 |
| Purchases | 4 | 18 |
| Conversion rate | 9.30% | 31.58% |

- Relative conversion lift: +239.47%
- Absolute conversion lift: +22.28 percentage points
- P-value: approximately 0.0080
- Significance threshold: 0.05

The observed difference meets the configured
statistical significance threshold within the
simulated experiment.

These results do not establish real customer impact
or production readiness.

**Recommendation: REVIEW EXPRESS CHECKOUT**

## Flagsmith Integration

FlagPilot AI integrates with Flagsmith for:

- Feature flag retrieval through the SDK.
- Development experimentation evidence.
- Historical feature publication and rollback evidence.
- Independent verification of the final feature state.

A separate human-controlled Development workflow
previously demonstrated:

    Demo banner OFF -> ON -> OFF

The hosted application displays historical evidence
without replaying those management operations.

The runtime uses a restricted read-only Flagsmith
wrapper. Management credentials are not required
by the hosted application.

## Google Gemini Integration

Gemini provides:

- Experiment interpretation.
- Risk assessment.
- Natural-language question answering.
- Advisory release recommendations.

Canonical experiment metrics are calculated and
formatted deterministically in Python.

The tested primary model is gemini-3.5-flash-lite.

Configured fallback models and rule-based responses
support graceful degradation.

AI-generated responses remain advisory and may
contain inaccuracies.

## Architecture

```mermaid
flowchart TD
    U[Authorized Reviewer] --> G[Gradio Dashboard]
    G --> E[Experiment Intelligence]
    G --> A[Gemini AI Analyst and Assistant]
    G --> R[Release Governance]
    G --> F[Read-only Flagsmith SDK]
    E --> S[Frozen Simulated Dataset]
    E --> A
    R --> P[Persistent Approval Storage]
    M[Historical Management Evidence] --> C[Unified Audit Centre]
    P --> C
    C --> G
    R --> B[Production Rollout Blocked]
```

See [Architecture Documentation](docs/ARCHITECTURE.md).

## Safety and Governance

- Human review is required.
- Production rollout is blocked.
- Feature configuration changes are blocked.
- Live event ingestion is blocked.
- Runtime publication and rollback are blocked.
- Historical management evidence is separated
  from simulated experiment results.
- Human decisions do not authorize automatic rollout.

Approval storage uses schema validation, SHA-256
integrity checks and atomic file replacement.

The application is designed for a single runtime
instance with persistent storage.

It is not an enterprise authorization platform
or an immutable audit ledger.

## Technology Stack

- Python 3.13
- Gradio
- Flagsmith Python SDK
- Google Gemini API
- Pandas
- NumPy
- SciPy
- Matplotlib
- Railway
- GitHub
- JSON-based persistent storage

## Local Setup

Clone or download the repository.

Open a terminal in the project root.

Create a virtual environment:

    python -m venv .venv

Activate on Linux or macOS:

    source .venv/bin/activate

Activate on Windows Command Prompt:

    .venv/Scripts/activate.bat

Install the pinned dependencies:

    python -m pip install -r requirements.txt

Configure these environment variables:

| Variable | Purpose |
|---|---|
| GEMINI_API_KEY | Gemini API access |
| FLAGSMITH_ENVIRONMENT_KEY | Development SDK key |
| FLAGPILOT_USERNAME | Dashboard username |
| FLAGPILOT_PASSWORD | Password of at least 12 characters |
| FLAGPILOT_DATA_DIR | Separate writable storage directory |

Optional environment variables:

- FLAGPILOT_PROJECT_DIR
- PORT

Use your own credentials and a secret manager
or environment variables.

Never commit API keys or dashboard credentials.

The application does not automatically load
a local .env file.

Start the application:

    python app.py

The default local port is 7860.

## Railway Deployment

- Start command: python app.py
- Application replicas: 1
- Persistent volume mount: /data
- FLAGPILOT_DATA_DIR: /data/flagpilot
- HTTPS public networking
- Password-protected dashboard

The application uses the hosting provider's PORT
environment variable when supplied.

## Validation

The corrected candidate passed:

- 51/51 pre-documentation release integrity checks.
- 15/15 Python source compilation checks.
- 7/7 pinned dependency checks.
- 6/6 assistant prompt regression tests.
- 2/2 live Gemini numerical tests.
- Standalone application startup.
- Eight-tab dashboard reconstruction.
- 6/6 runtime safety restrictions.
- Isolated approval persistence and callback tests.

The original Railway release passed browser authentication and
restart persistence verification. The corrected hosted release passed
8/8 module checks, including fresh AI analysis, numerical consistency,
read-only Flagsmith connectivity and human review recording.
Four existing reviews survived redeployment; a fifth approval was
recorded afterward, bringing the unified audit to ten records
(five human reviews and five historical management events).
Production rollout and management writes remain blocked.
The fifth review has not been independently restart-tested.

See [Validation Summary](docs/VALIDATION.md).

## Limitations

- Experiment metrics are based on simulated users.
- AI responses may contain inaccuracies.
- Statistical significance does not establish
  production readiness.
- Historical management evidence does not provide
  live management execution capability.
- Reviewer labels are self-reported.
- Storage is designed for a single instance.
- Checksums are not digital signatures.
- Hosting availability depends on provider resources
  and available credits.

## Future Scope

- Real-world experiment integrations.
- Role-based approval workflows.
- Multi-stage release policies.
- Centralized audit storage.
- Continuous risk monitoring.
- Comprehensive AI output validation.

## Project Vision

FlagPilot AI demonstrates how feature experimentation,
AI-assisted reasoning and human governance can work
together without granting autonomous production
deployment authority.


## Public Evidence Disclosure

Public submission copy of historical Development management evidence. Version identifiers are pseudonymized and numeric resource identifiers are redacted. Original evidence is preserved privately. Checksums apply to this sanitized copy.
