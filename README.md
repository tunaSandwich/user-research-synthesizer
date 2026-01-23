# research-synthesizer

Automated user research synthesis pipeline. Receives Fathom interview webhooks, combines with survey data, and generates continuously-updated research reports using Claude.

## How it works

```mermaid
flowchart LR
    subgraph Inputs
        F[Fathom Webhook]
        D[(data/*.csv)]
    end
    
    subgraph Pipeline
        A[app.py] --> B[fathom.py]
        B --> C[reports.py]
        C --> S[synthesis.py]
        S --> C
    end
    
    subgraph Outputs
        R[outputs/initiative/report.md]
    end
    
    F --> A
    D --> C
    C --> R
```

**Flow**: Webhook received → parse interview → load existing report + survey data → Claude synthesizes → write updated report

## Setup

```bash
# Clone and install
git clone https://github.com/yourorg/research-synthesizer.git
cd research-synthesizer
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Configure
cp .env.example .env

# Create data directories
mkdir -p data outputs
```

## Configuration

**Environment variables** (`.env`):
```
ANTHROPIC_API_KEY=sk-ant-...
FATHOM_WEBHOOK_SECRET=optional
```

**Initiatives** (`config.json`):
```json
{
  "initiatives": {
    "onboarding": {
      "name": "Onboarding Research",
      "description": "New user friction points"
    }
  },
  "default_initiative": "general"
}
```

## Usage

### Start the server

```bash
uvicorn app:app --reload --port 8000
```

### Configure Fathom webhook

1. Go to Fathom → Settings → API Access → Generate API Key
2. Settings → Integrations → Webhooks → Add
3. URL: `https://your-domain.com/webhook/fathom`
4. Enable: Summary, Action Items, Transcript

### Name your meetings

Use initiative prefix in meeting titles for automatic routing:

- `[onboarding] Interview - Sarah Chen` → `outputs/onboarding/report.md`
- `[checkout] User Test - Mike` → `outputs/checkout/report.md`
- `Random Meeting` → `outputs/general/report.md`

### Add survey data

Drop CSV or markdown files in `data/`. They'll be included in all synthesis runs.

```
data/
├── survey_results.csv
├── nps_responses.csv
└── researcher_notes.md
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/webhook/fathom` | Receive Fathom interview webhook |
| GET | `/health` | Health check |

## Testing

Run tests locally:
```bash
pytest -v
```

Tests run automatically on GitHub Actions for:
- Pull requests to main
- Pushes to main branch

Test coverage includes:
- Unit tests for all modules
- Integration tests with mocked external services
- Full webhook → report pipeline testing

## Project structure

```
├── app.py           # FastAPI routes
├── config.py        # Settings and config loading
├── fathom.py        # Webhook payload parsing
├── synthesis.py     # Claude API + prompts
├── reports.py       # File I/O for reports and data
├── config.json      # Initiative definitions
├── data/            # Survey CSVs, researcher notes (gitignored)
├── outputs/         # Generated reports (gitignored)
├── tests/           # Test suite
│   ├── conftest.py  # Shared fixtures
│   ├── test_fathom.py
│   ├── test_config.py
│   ├── test_reports.py
│   └── test_integration_simple.py
└── .github/
    └── workflows/
        └── test.yml # CI/CD pipeline
```

## Deployment

- [Railway](https://railway.app)

Set environment variables in your platform's dashboard.
