# PhishShield AI

PhishShield AI is an AI + blockchain-based phishing detection and threat intelligence platform.

## Architecture

The platform consists of five core components:
1. **Extension (`/extension`)**: A Chrome/Edge Manifest V3 browser extension for real-time protection and reporting.
2. **Backend (`/backend`)**: A FastAPI Python service providing the core detection engine APIs and database management.
3. **ML Pipeline (`/ml`)**: Training and inference pipeline for phishing detection models.
4. **Portal (`/portal`)**: A React + TypeScript web application for public complaints and investigator dashboards.
5. **Blockchain (`/blockchain`)**: Smart contracts for the decentralized threat-intelligence repository.

## Getting Started

### Local Development
To run the primary services locally, you can use docker-compose:
```bash
cd infra
docker-compose up -d
```
This will start the backend service (port 8000), the PostgreSQL database, and the portal web app.

For more detailed information, see `docs/ARCHITECTURE.md`.
