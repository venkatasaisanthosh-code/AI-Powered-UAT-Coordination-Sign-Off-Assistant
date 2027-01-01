# AcceptIQ

### AI-Powered UAT Coordination & Evidence Intelligence Platform

AcceptIQ is an intelligent User Acceptance Testing (UAT) management platform designed to simplify software validation, coordinate testing workflows, and improve release confidence. It brings requirements management, test planning, execution tracking, evidence validation, defect management, and release sign-off into one centralized workspace.

Built with a modern full-stack architecture, AcceptIQ combines AI-powered document intelligence with structured testing workflows to help teams manage complex UAT processes more efficiently.

---

## Overview

Software releases require coordination between business stakeholders, QA engineers, developers, and project managers. Traditional UAT processes often involve disconnected spreadsheets, scattered evidence, manual tracking, and fragmented communication.

AcceptIQ addresses these challenges by providing a centralized platform where teams can manage the complete UAT lifecycle, from requirement intake to final release approval.

### Key Capabilities

- **Requirements Management:** Organize, track, and manage business and testing requirements.
- **AI-Powered Document Intelligence:** Process project documents and extract useful requirement-related information.
- **Test Planning & Execution:** Coordinate test cycles, manage test cases, and monitor execution progress.
- **Evidence Management:** Upload, organize, and validate testing evidence.
- **Defect Tracking:** Record, prioritize, and manage issues discovered during testing.
- **Release Readiness:** Monitor testing progress and evaluate release readiness.
- **Digital Sign-Off:** Coordinate formal approvals and maintain sign-off records.
- **Jira Integration:** Support issue-management workflows through Jira integration.
- **Reporting:** Generate structured reports and testing documentation.

---

## Technology Stack

| Layer                    | Technologies                     |
| ------------------------ | -------------------------------- |
| Frontend                 | React.js, TypeScript, Vite       |
| Backend                  | Python, FastAPI                  |
| Database                 | PostgreSQL                       |
| ORM & Migrations         | SQLModel / SQLAlchemy, Alembic   |
| API                      | REST APIs                        |
| AI & Document Processing | AI-powered document intelligence |
| Testing                  | Pytest, Playwright               |
| Development Tools        | Git, Docker, npm                 |

---

## System Architecture

AcceptIQ follows a modular full-stack architecture.

```text
                 ACCEPTIQ PLATFORM
                        |
          +-------------+-------------+
          |                           |
     FRONTEND                     BACKEND
   React + TypeScript               FastAPI
          |                           |
          |                     REST API Layer
          |                           |
          |              +------------+------------+
          |              |            |            |
          |         Requirements   Evidence     Defects
          |              |            |            |
          |              +------------+------------+
          |                           |
          |                    Business Logic
          |                           |
          |                AI & Document Processing
          |                           |
          |                     PostgreSQL
          |
       User Interface
          |
   UAT Workflow Management
```

---

## Core Modules

### 1. Requirements Management

Centralized management of business requirements, traceability, and testing-related information.

### 2. Test Execution Management

Organize UAT activities, monitor execution progress, and maintain testing records.

### 3. Evidence Intelligence

Manage testing evidence and support evidence validation as part of the testing lifecycle.

### 4. Defect Management

Track discovered defects, maintain issue information, and support resolution workflows.

### 5. Release Readiness

Bring testing progress, evidence, and defect information together to support release decisions.

### 6. Sign-Off Management

Support structured approval workflows and formal UAT sign-off documentation.

---

## Getting Started

### Prerequisites

Install the following tools before running the application:

- Python 3.11+
- Node.js and npm
- PostgreSQL
- Git

Docker may also be used where supported by the project configuration.

### 1. Clone the Repository

```bash
git clone https://github.com/venkatasaisanthosh-code/AI-Powered-UAT-Coordination-Sign-Off-Assistant.git

cd AI-Powered-UAT-Coordination-Sign-Off-Assistant
```

### 2. Configure Environment Variables

Create your local environment configuration using the provided example files.

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Update the database connection and other required configuration values.

Never commit `.env` files, API keys, passwords, or private credentials.

### 3. Backend Setup

```bash
cd backend

python -m venv .venv
```

Activate the environment.

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the backend using the project's configured FastAPI entry point.

### 4. Frontend Setup

Open another terminal:

```bash
cd frontend

npm install

npm run dev
```

### 5. Access the Application

Open the frontend URL displayed by Vite in your terminal.

The backend API documentation is available at the configured FastAPI `/docs` endpoint when the backend is running.

> Note: Database initialization, migrations, required environment variables, and backend startup commands should follow the project's configuration.

---

## Testing

AcceptIQ includes backend and frontend testing workflows.

### Backend Tests

```bash
cd backend

pytest
```

### Frontend Build

```bash
cd frontend

npm run build
```

### Frontend End-to-End Tests

```bash
npx playwright test
```

---

## Project Structure

```text
AcceptIQ/
│
├── backend/
│   ├── app/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── features/
│   │   ├── hooks/
│   │   └── lib/
│   ├── tests/
│   └── package.json
│
├── docs/
│   ├── screenshots/
│   ├── TESTING.md
│   └── FINAL_QUALITY_REPORT.md
│
├── scripts/
├── fixtures/
├── infra/
├── .env.example
├── .gitignore
└── README.md
```

---

## Security & Engineering

Security and maintainability are important parts of the platform's engineering approach.

- Environment-based configuration.
- Structured backend architecture.
- Database migration management.
- API-based frontend/backend communication.
- Automated testing workflows.
- Separation of application modules.
- Sensitive configuration excluded from version control.

---

## Future Enhancements

- Advanced AI-assisted requirement analysis.
- Enhanced automated test-case generation.
- Intelligent evidence quality assessment.
- Advanced UAT analytics and dashboards.
- Expanded third-party integrations.
- Improved release-risk analysis.

##

---

## License

This project is distributed under the license specified in the repository. Refer to the LICENSE file for details.

---

**AcceptIQ — Bringing Requirements, Testing, Evidence, and Release Decisions Together.**
