# AI Research → Decision Engine

## Overview
AI Research → Decision Engine is a lightweight multi-agent decision-support application built to demonstrate AI orchestration. It takes a business, product, or startup question and turns it into a structured recommendation through four specialized agents: Researcher, Analyst, Skeptic, and Decision Agent.

The project is intentionally small, one-page, and easy to understand in under five minutes. It is designed for demo clarity rather than feature breadth.

## Why I Built This
This project was built to demonstrate “Model Jockey” capability in a practical way:
- orchestrating AI systems rather than relying on a single prompt
- producing stronger outputs through role-based decomposition
- minimizing human effort while improving output quality

## What It Does
- The user enters a business question.
- The Researcher frames the problem, assumptions, and evaluation criteria.
- The Analyst evaluates opportunity, feasibility, user pain points, and risk.
- The Skeptic challenges assumptions and identifies missing evidence.
- The Decision Agent synthesizes the prior outputs into a final verdict.

The result is a single structured response with visible handoffs between agents.

## Architecture
```text
User Input
   -> Researcher Agent
   -> Analyst Agent
   -> Skeptic Agent
   -> Decision Agent
   -> Final Recommendation
```

Each step is a separate model-style invocation with explicit handoffs. In `openai` mode, the backend makes four direct OpenAI SDK calls. In `mock` mode, the same orchestration flow runs locally with deterministic agent outputs so the app can be demoed without an API key.

## Tech Stack
- Python
- FastAPI
- OpenAI API
- HTML/CSS/JavaScript
- Pydantic
- SQLite
- Docker

## Project Structure
```text
.
├── agents.py
├── main.py
├── openai_client.py
├── schemas.py
├── storage.py
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── styles.css
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

## Setup
1. Clone the repo.
2. Create a virtual environment.
3. Install dependencies.
4. Copy `.env.example` to `.env`.
5. Choose a provider mode:
   - `AI_PROVIDER=mock` for local demo mode with no API key
   - `AI_PROVIDER=openai` to use the OpenAI API
6. If using OpenAI, add `OPENAI_API_KEY`.
7. Run `uvicorn`.

## Environment Variables
- `AI_PROVIDER`: `mock` or `openai`
- `OPENAI_API_KEY`: required only when `AI_PROVIDER=openai`
- `OPENAI_MODEL`: model name for all four OpenAI-backed agents
- `APP_ENV`: optional environment label such as `development`

## Running Locally
### Windows PowerShell
```powershell
# AI Research → Decision Engine

## Overview
AI Research → Decision Engine is a lightweight multi-agent decision-support application built to demonstrate AI orchestration. It takes a business, product, or startup question and turns it into a structured recommendation through four specialized agents: Researcher, Analyst, Skeptic, and Decision Agent.

The project is intentionally small, one-page, and easy to understand in under five minutes. It is designed for demo clarity rather than feature breadth.

## Why I Built This
This project was built to demonstrate “Model Jockey” capability in a practical way:
- orchestrating AI systems rather than relying on a single prompt
- producing stronger outputs through role-based decomposition
- minimizing human effort while improving output quality

## What It Does
- The user enters a business question.
- The Researcher frames the problem, assumptions, and evaluation criteria.
- The Analyst evaluates opportunity, feasibility, user pain points, and risk.
- The Skeptic challenges assumptions and identifies missing evidence.
- The Decision Agent synthesizes the prior outputs into a final verdict.

The result is a single structured response with visible handoffs between agents.

## Architecture
```text
User Input
   -> Researcher Agent
   -> Analyst Agent
   -> Skeptic Agent
   -> Decision Agent
   -> Final Recommendation
```

Each step is a separate model-style invocation with explicit handoffs. In `openai` mode, the backend makes four direct OpenAI SDK calls. In `mock` mode, the same orchestration flow runs locally with deterministic agent outputs so the app can be demoed without an API key.

## Tech Stack
- Python
- FastAPI
- OpenAI API
- HTML/CSS/JavaScript
- Pydantic
- SQLite
- Docker

## Project Structure
```text
.
├── agents.py
├── main.py
├── openai_client.py
├── schemas.py
├── storage.py
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── styles.css
├── .env.example
├── Dockerfile
├── requirements.txt
└── README.md
```

## Setup
1. Clone the repo.
2. Create a virtual environment.
3. Install dependencies.
4. Copy `.env.example` to `.env`.
5. Choose a provider mode:
   - `AI_PROVIDER=mock` for local demo mode with no API key
   - `AI_PROVIDER=openai` to use the OpenAI API
6. If using OpenAI, add `OPENAI_API_KEY`.
7. Run `uvicorn`.

## Environment Variables
- `AI_PROVIDER`: `mock` or `openai`
- `OPENAI_API_KEY`: required only when `AI_PROVIDER=openai`
- `OPENAI_MODEL`: model name for all four OpenAI-backed agents
- `APP_ENV`: optional environment label such as `development`

## Running Locally
### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`.

## No-Key Demo Mode
The app can run without an OpenAI API key.

Use:
```env
AI_PROVIDER=mock
```

In this mode, the app still runs the full four-agent orchestration and UI workflow, but the agent outputs are generated locally for demo purposes. This is useful for recruiter walkthroughs, local development, and environments where an API key is unavailable.

To use the real API instead:
```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
```

## Sample Questions to Try
- Should I build an AI resume tailoring SaaS for college students?
- Should I launch a niche CRM for independent fitness coaches?
- Should I build an internal AI support-ticket summarizer for fintech teams?
- Should I start an AI-powered mock interview product?
- Should I build a contract clause explainer for small law firms?

## How to Demo This in 60 Seconds
1. Open the app.
2. Paste a business or product question into the main textarea.
3. Click `Run Decision Engine`.
4. Walk through the four agent panels in sequence.
5. Highlight the final verdict, confidence score, and MoJo-style metrics.

If needed, use `AI_PROVIDER=mock` so the demo works without external dependencies.

## Why This Fits the Model Jockey Assignment
- It uses multi-agent orchestration rather than a single hidden prompt.
- It defines structured interfaces between agents with explicit dependencies.
- It improves output quality through decomposition and role specialization.
- It requires minimal human input: one question plus optional context.
- It makes the workflow visible instead of burying everything inside prompting.

## Limitations
- No live web search by default
- Outputs depend on model quality in OpenAI mode and heuristic quality in mock mode
- Prototype intended for decision support, not factual certainty
- No user authentication or production deployment features

## Future Improvements
- Add web search grounding
- Add citation support
- Add run history and evaluation scoring
- Compare outputs across models
- Add an agent retry loop if the Skeptic finds weak evidence

## Resume Alignment
This build maps well to experience in:
- Python and ML systems
- RAG / GenAI workflows
- API-based orchestration
- practical analytics and model evaluation mindset

## Deployment
This project is easy to deploy on Render or Railway as a single web service. Set the same environment variables and run:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

`mock` mode is especially convenient for quick hosted demos because it removes the API key dependency.

## Additional Constraints
- No user accounts
- No persistent chat history beyond simple SQLite run storage
- No background workers
- No vector database
- No LangChain
- Direct OpenAI SDK calls in live mode
- One-page UI only

.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate OR .venv/Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000`.

## No-Key Demo Mode
The app can run without an OpenAI API key.

Use:
```env
AI_PROVIDER=mock
```

In this mode, the app still runs the full four-agent orchestration and UI workflow, but the agent outputs are generated locally for demo purposes. This is useful for recruiter walkthroughs, local development, and environments where an API key is unavailable.

To use the real API instead:
```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
```

## Sample Questions to Try
- Should I build an AI resume tailoring SaaS for college students?
- Should I launch a niche CRM for independent fitness coaches?
- Should I build an internal AI support-ticket summarizer for fintech teams?
- Should I start an AI-powered mock interview product?
- Should I build a contract clause explainer for small law firms?

## How to Demo This in 60 Seconds
1. Open the app.
2. Paste a business or product question into the main textarea.
3. Click `Run Decision Engine`.
4. Walk through the four agent panels in sequence.
5. Highlight the final verdict, confidence score, and MoJo-style metrics.

If needed, use `AI_PROVIDER=mock` so the demo works without external dependencies.

## Why This Fits the Model Jockey Assignment
- It uses multi-agent orchestration rather than a single hidden prompt.
- It defines structured interfaces between agents with explicit dependencies.
- It improves output quality through decomposition and role specialization.
- It requires minimal human input: one question plus optional context.
- It makes the workflow visible instead of burying everything inside prompting.

## Limitations
- No live web search by default
- Outputs depend on model quality in OpenAI mode and heuristic quality in mock mode
- Prototype intended for decision support, not factual certainty
- No user authentication or production deployment features

## Future Improvements
- Add web search grounding
- Add citation support
- Add run history and evaluation scoring
- Compare outputs across models
- Add an agent retry loop if the Skeptic finds weak evidence

## Resume Alignment
This build maps well to experience in:
- Python and ML systems
- RAG / GenAI workflows
- API-based orchestration
- practical analytics and model evaluation mindset

## Deployment
This project is easy to deploy on Render or Railway as a single web service. Set the same environment variables and run:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

`mock` mode is especially convenient for quick hosted demos because it removes the API key dependency.

## Additional Constraints
- No user accounts
- No persistent chat history beyond simple SQLite run storage
- No background workers
- No vector database
- No LangChain
- Direct OpenAI SDK calls in live mode
- One-page UI only
