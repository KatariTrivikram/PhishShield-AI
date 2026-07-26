# Architecture Overview

## Component Data Flow

PhishShield AI operates through a series of interconnected services:

```
[Browser Extension] 
       │ (1. analyze page / report threat)
       ▼
[FastAPI Backend] ──(2. analyze)──▶ [ML Model & Threat Intel APIs]
       │
       │ (3. report)
       ▼
[PostgreSQL Database]
       │
       │ (4. review)
       ▼
[Investigator Portal] ──(5. verify & write)──▶ [Blockchain Repository]
```

1. **Browser Extension**: Monitors active tabs, submits content to the backend for real-time analysis, and provides a UI for users to report phishing.
2. **FastAPI Backend**: Acts as the central orchestrator. It handles API requests, enforces rate limits and CORS, and logs activity.
3. **ML Pipeline & Intel**: Evaluates URLs and page content to return a risk score.
4. **Portal**: Allows public users to check URL safety or submit complaints, and provides authenticated investigators with a dashboard to review reports.
5. **Blockchain Repository**: Once an investigator verifies a phishing threat, the hash and metadata are permanently recorded on a decentralized ledger via smart contracts.
