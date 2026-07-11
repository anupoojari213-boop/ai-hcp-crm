"""
The 5 LangGraph tools for the HCP Log Interaction agent.

1. log_interaction        (required)
2. edit_interaction        (required)
3. suggest_follow_ups      (custom)
4. search_materials        (custom)
5. summarize_voice_note    (custom)

Every tool calls the LLM (Groq) for its actual reasoning/extraction work and
returns a JSON-serializable dict that becomes the `state_patch` sent to the frontend.
Nothing here is hard-coded logic pretending to be AI.
"""

import json
import os
from langchain_core.tools import tool
from langchain_groq import ChatGroq

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0,
    api_key=os.environ["GROQ_API_KEY"],
)

# A small mock materials catalog for the search_materials tool to search against.
MATERIALS_CATALOG = [
    {"id": "m1", "name": "OncoBoost Phase III Brochure"},
    {"id": "m2", "name": "Product X Efficacy One-Pager"},
    {"id": "m3", "name": "Cardio Safety Data Sheet"},
    {"id": "m4", "name": "Patient Support Program Flyer"},
    {"id": "m5", "name": "Dosing Guide - Product X"},
]


def _extract_json(text: str) -> dict:
    """LLMs sometimes wrap JSON in prose or code fences. Strip that defensively."""
    text = text.strip()
    if "```" in text:
        text = text.split("```")[1]
        text = text.replace("json", "", 1).strip()
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1:
        text = text[start:end + 1]
    return json.loads(text)


@tool
def log_interaction(user_message: str) -> dict:
    """Extracts structured HCP interaction details from free-text and returns
    a patch to populate the Log Interaction form. Use this when the user is
    describing a NEW interaction that hasn't been logged yet."""
    prompt = f"""You are a life-sciences CRM assistant. Extract structured data from
the field rep's message below and return ONLY valid JSON (no prose, no markdown fences)
matching this schema. Omit keys you cannot confidently infer. Use today's date if the
user says "today". Sentiment must be one of Positive, Neutral, Negative.

Schema:
{{
  "hcp_name": string,
  "interaction_type": "Meeting" | "Call" | "Email" | "Conference",
  "date": "YYYY-MM-DD",
  "topics_discussed": string,
  "sentiment": "Positive" | "Neutral" | "Negative",
  "materials_shared": [{{"id": string, "name": string}}],
  "outcomes": string
}}

Field rep message: "{user_message}"

JSON:"""
    response = llm.invoke(prompt)
    patch = _extract_json(response.content)
    return {"state_patch": patch, "tool_used": "log_interaction"}


@tool
def edit_interaction(user_message: str, current_state_json: str) -> dict:
    """Modifies fields of an ALREADY-LOGGED interaction based on a follow-up
    instruction, e.g. 'change sentiment to negative'. Only returns the fields
    that changed; everything else in the form stays as-is."""
    prompt = f"""The field rep already logged this interaction:
{current_state_json}

They now say: "{user_message}"

Return ONLY valid JSON containing JUST the fields that should change (a partial patch).
Do not repeat unchanged fields. Do not add commentary.

JSON:"""
    response = llm.invoke(prompt)
    patch = _extract_json(response.content)
    return {"state_patch": patch, "tool_used": "edit_interaction"}


@tool
def suggest_follow_ups(current_state_json: str) -> dict:
    """Generates 2-3 suggested follow-up actions based on the current interaction
    state (topics discussed, sentiment, outcomes)."""
    prompt = f"""Based on this logged HCP interaction:
{current_state_json}

Suggest 2-3 concise, actionable follow-up tasks a pharma field rep should do next.
Return ONLY valid JSON: {{"ai_suggested_follow_ups": ["...", "..."]}}

JSON:"""
    response = llm.invoke(prompt)
    patch = _extract_json(response.content)
    return {"state_patch": patch, "tool_used": "suggest_follow_ups"}


@tool
def search_materials(query: str) -> dict:
    """Searches the materials catalog for items matching the query and returns
    them as candidates to add to Materials Shared."""
    prompt = f"""Catalog:
{json.dumps(MATERIALS_CATALOG)}

User is searching for materials matching: "{query}"

Return ONLY valid JSON: {{"materials_shared": [<matching catalog items>]}}
Pick items whose name is semantically relevant to the query. If none match, return an empty list.

JSON:"""
    response = llm.invoke(prompt)
    patch = _extract_json(response.content)
    return {"state_patch": patch, "tool_used": "search_materials"}


@tool
def summarize_voice_note(transcript: str) -> dict:
    """Summarizes a raw voice-note transcript into a clean Topics Discussed entry."""
    prompt = f"""Summarize the following voice-note transcript from a field rep into
a concise, professional "Topics Discussed" note (2-4 sentences, no filler words).

Transcript: "{transcript}"

Return ONLY valid JSON: {{"topics_discussed": "..."}}

JSON:"""
    response = llm.invoke(prompt)
    patch = _extract_json(response.content)
    return {"state_patch": patch, "tool_used": "summarize_voice_note"}


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    suggest_follow_ups,
    search_materials,
    summarize_voice_note,
]
