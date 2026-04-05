
# Parking Chatbot - Stage 2 (Human-in-the-Loop Agent, SQLite + FAISS)

This project implements **Stage 2** of the parking assistant chatbot. It extends the Stage 1 RAG chatbot with a **second agent** that interacts with the administrator and handles reservation approval or refusal.

## Stage 2 scope covered

This version covers the required tasks:

1. **Second agent implemented with LangChain-compatible components**
2. **Reservation request escalation to the administrator**
3. **Administrator response handling (APPROVE / REFUSE)**
4. **Communication between the user-facing chatbot and the administrator-facing agent**
5. **Persistent storage of reservation and approval state in SQLite**

## Architecture

- **Agent 1 - User-facing parking chatbot**
  - answers questions using RAG
  - collects reservation data interactively
  - stores reservation in SQLite
  - escalates completed requests for admin approval

- **Agent 2 - Administrator agent**
  - generates approval requests using a LangChain `PromptTemplate`
  - stores admin request records
  - receives and parses administrator decisions
  - updates reservation status to `APPROVED` or `REFUSED`

- **Static knowledge** -> FAISS local vector index
- **Dynamic data** -> SQLite
- **Workflow/orchestration** -> LangGraph-style routing class (`ParkingFlow`)

## Project structure

```text
app/
  admin_agent.py       # second agent for admin escalation and decision handling
  chatbot.py           # user-facing agent logic
  config.py            # application settings
  evaluation.py        # latency / precision / recall helpers
  guardrails.py        # PII + sensitive-content filtering
  knowledge_base.py    # FAISS retriever + local embeddings + safe context retrieval
  langgraph_flow.py    # routing between user flow and admin flow
  models.py            # chat, reservation, and admin request models
  reservation.py       # reservation field collection logic
  sqlite_store.py      # SQLite schema and persistence
data/
  static/parking_faq.md
tests/
  test_admin_agent.py
  test_chatbot.py
  test_langgraph_flow.py
  test_sqlite_store.py
.github/workflows/ci.yml
main.py
requirements.txt
```

## Human-in-the-loop flow

1. User asks to reserve a parking space
2. Chatbot collects:
   - first name
   - last name
   - car number
   - reservation start
   - reservation end
3. Completed reservation is saved with status `PENDING_ADMIN_CONFIRMATION`
4. Administrator agent creates an approval request
5. Human administrator replies with:
   - `APPROVE - reason`
   - `REFUSE - reason`
6. Administrator agent updates the reservation status
7. User receives the final outcome

## Quick start

### 1. Create a virtual environment

#### Windows PowerShell
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the demo

```bash
python main.py
```

### 4. Run tests

```bash
python -m pytest
```

## Example admin interaction

Example user flow:

```text
User: I want to reserve a parking space
Bot: Please provide your first name.
...
Bot: Your reservation request has been collected and escalated to the administrator for approval.
```

Example admin flow:

```text
Admin: APPROVE - slot is available
System: reservation status updated to APPROVED
```

## Repository submission text

```text
Repository:
https://github.com/<your-username>/parking-chatbot-stage2

The repository contains:
- Stage 2 parking chatbot implemented in Python
- RAG-based architecture with SQLite + FAISS
- A second administrator agent for human-in-the-loop approval
- Reservation escalation and admin response handling
- Automated tests
- CI-ready project structure
- README with setup, usage, architecture, and flow description
```
