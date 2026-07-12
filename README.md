# AI-First CRM — HCP Log Interaction Module

An AI-first "Log Interaction" screen for pharma field reps. The left panel is a
structured form; the right panel is a chat-based AI Assistant. **The form is never
edited by hand** — every field is written by a LangGraph agent that interprets the
rep's natural-language messages and returns structured patches to the form state.

## Architecture

```
React (Redux Toolkit)  <--HTTP/JSON-->  FastAPI  -->  LangGraph agent  -->  Groq LLM
        |                                   |
   form state mirrors            saves finalized interactions
   backend schema exactly              to Postgres
```

1. User types a message in the chat panel (right side).
2. Frontend POSTs `{ message, current_state }` to `POST /chat`.
3. The LangGraph agent classifies intent (`classify_intent` node) and routes to one
   of 5 tool nodes.
4. Each tool calls the Groq LLM (`openai/gpt-oss-20b`) to do the actual extraction/reasoning
   and returns a **partial JSON patch** — only the fields that should change.
5. FastAPI returns `{ agent_reply, state_patch, tool_used }`.
6. Frontend dispatches `applyPatch(state_patch)` to Redux, which merges it into the
   form state. The left panel re-renders automatically — no manual typing involved.

## The 5 LangGraph Tools

| Tool | Purpose |
|---|---|
| `log_interaction` | Extracts a full new interaction (HCP name, sentiment, topics, materials, etc.) from free text. |
| `edit_interaction` | Diffs a correction instruction (e.g. "change sentiment to negative") against current state, returns only changed fields. |
| `suggest_follow_ups` | Generates 2–3 follow-up actions based on the logged topics/outcomes. |
| `search_materials` | Searches a materials catalog and returns matches to attach under Materials Shared. |
| `summarize_voice_note` | Turns a raw transcript into a clean Topics Discussed summary. |

All five are LangGraph tool nodes wired into a `StateGraph` with an LLM-driven
routing node (`classify_intent`) — routing is not keyword/if-else based.

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # add your GROQ_API_KEY and DATABASE_URL
uvicorn main:app --reload --port 8000
```

Requires a running Postgres instance matching `DATABASE_URL` in `.env`
(or point it at any Postgres/MySQL-compatible connection string).

Get a Groq API key at https://console.groq.com.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env            # VITE_API_BASE=http://localhost:8000
npm run dev
```

Open http://localhost:5173.

## Try it

Type into the chat panel:

- `"Today I met Dr. Smith, discussed Product X efficacy, sentiment was positive, shared the brochure."` → fills the whole form.
- `"Change the sentiment to negative"` → updates only sentiment.
- `"Suggest some follow-ups"` → populates AI Suggested Follow-ups.
- `"Find me the oncology brochure"` → searches materials catalog.
- Paste a rough spoken transcript → get it cleaned into Topics Discussed.

## Tech Stack

- Frontend: React + Redux Toolkit, Google Inter font
- Backend: FastAPI
- AI Agent: LangGraph
- LLM: Groq (`openai/gpt-oss-20b`). Note: the assignment originally specified `gemma2-9b-it`, but Groq deprecated this model in August 2025, and its suggested replacement `llama-3.1-8b-instant` was also later deprecated. `openai/gpt-oss-20b` is Groq's current active recommendation with equivalent fast-inference characteristics.
- DB: PostgreSQL (SQLAlchemy)
