# Pinecrest AI Email Automation

An AI-powered browse-abandonment email workflow for the fictional Pinecrest Outdoor store. It generates three emails per product (three subject options each) and runs automated QA for missing/incorrect links, price mismatches, and unsupported product claims.

## Architecture

- **n8n:** workflow orchestration and repeatable CSV processing.
- **Python + FastAPI:** generation and QA API.
- **OpenAI:** email drafting and conservative product-claim review.
- **Pydantic:** input/output validation.

## Requirements

- Python 3.11+
- An OpenAI API key with API billing/credits enabled
- n8n (local or hosted)

## Run the Python API locally

```bash
# 1. Create and activate a virtual environment
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env from the example
# Windows PowerShell:
Copy-Item .env.example .env
# macOS/Linux:
cp .env.example .env

# 4. Edit .env and add your OpenAI API key

# 5. Start the API
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000/docs and try `POST /generate`.

## API example

```json
{
  "sku": "PC-102",
  "name": "Ember Mini Camp Stove",
  "price": 49.00,
  "description": "Canister stove, 3.1 oz, boils 1L in 3.5 min, piezo igniter",
  "url": "https://pinecrest.example/ember-stove"
}
```

Health check: `GET http://localhost:8000/health`

## Run tests

```bash
pytest -q
```

## n8n workflow design

1. Manual Trigger
2. Read Binary File (select `data/products.csv`) or use a CSV file trigger appropriate to your n8n installation.
3. Extract From File: CSV to JSON.
4. Loop Over Items (batch size 1).
5. HTTP Request:
   - Method: `POST`
   - URL: `http://host.docker.internal:8000/generate` when n8n runs in Docker and the API runs on the host.
   - For local n8n without Docker, use `http://127.0.0.1:8000/generate`.
   - Send Body as JSON using the current item fields: `sku`, `name`, `price`, `description`, `url`.
6. Aggregate the API responses.
7. Convert to File / spreadsheet output and save the campaign output.

If both n8n and the API run in Docker Compose on the same network, use the API service name (for example `http://api:8000/generate`) instead of `host.docker.internal`.

## QA behavior

- Price and CTA URL checks are deterministic Python checks against the original CSV row.
- Product claims are reviewed by a second AI call against the supplied product description.
- Any uncertain claim is marked for human review.
- A `PASS` does not replace human approval. Review all copy before any real send.

## Important notes

- Pinecrest product data and `.example` URLs are fictional, as specified in the take-home brief. The links are placeholders and must not be treated as live product pages.
- This project generates drafts; it does not send marketing emails.
- Do not commit `.env` or expose API keys in GitHub.
