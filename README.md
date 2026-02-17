# Compliance Checker - Multi-Agent Backend

A sophisticated multi-service compliance checking system with Node.js orchestration and Python-based AI agents for automated compliance verification.

## Architecture

### Services

#### Node.js Service (Port 3000)
- Express-based REST API server
- Orchestrates requests between client and Python AI service
- Handles audit logging and request validation
- Manages service discovery and inter-service communication

#### Python Service (Port 8000)
- FastAPI application serving AI-powered compliance agents
- Contains three specialized agents:
  - **Text Agent**: Detects and extracts emails, phone numbers, and sensitive data
  - **Policy Agent**: Evaluates compliance against internal policies
  - **Decision Agent**: Makes final compliance decisions based on agent outputs
- LangGraph-based workflow orchestration

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.9+
- Node.js 16+

### Setup

1. Clone the repository:
```bash
git clone <repo-url>
cd compliance-checker
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Start services:
```bash
docker-compose up --build
```

4. Verify services are running:
   - Node Service: http://localhost:3000
   - Python Service: http://localhost:8000/docs

## API Documentation

See [API_EXAMPLES.md](API_EXAMPLES.md) for complete API documentation and examples.

## Project Structure

```
compliance-checker/
├── docker-compose.yml          # Multi-service orchestration
├── .env.example                # Environment template
├── README.md                   # This file
├── API_EXAMPLES.md             # Complete API documentation
│
├── node-service/               # Node.js Orchestrator
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── index.js           # Express server
│       ├── config.js          # Configuration
│       ├── pythonClient.js    # Python service client
│       └── auditLogger.js     # Audit logging
│
├── python-service/             # Python AI Service
│   ├── Dockerfile
│   ├── requirements.txt
│   └── src/
│       ├── main.py            # FastAPI application
│       ├── models/
│       │   └── schemas.py     # Pydantic models
│       ├── agents/            # AI Agents
│       │   ├── text_agent.py      # Email/Phone detection
│       │   ├── policy_agent.py    # Compliance evaluation
│       │   └── decision_agent.py  # Final decision
│       └── graph/
│           └── workflow.py    # LangGraph orchestration
│
└── logs/                       # Audit logs (auto-created)
    └── audit.json
```

## Features

- ✅ Multi-agent AI-powered compliance checking
- ✅ Distributed service architecture with Docker
- ✅ Comprehensive audit logging
- ✅ Async request handling
- ✅ Service discovery and orchestration
- ✅ RESTful API with validation

## Development

### Running Locally (Without Docker)

**Node Service:**
```bash
cd node-service
npm install
npm start
```

**Python Service:**
```bash
cd python-service
pip install -r requirements.txt
python src/main.py
```

## License

MIT
