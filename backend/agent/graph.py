"""
The LangGraph agent itself.

Flow:
  entry (classify_intent) --route--> one of the 5 tool nodes --> finalize --> END

classify_intent uses the LLM to decide which of the 5 tools fits the user's message.
This is the real "AI Agent Framework: LangGraph" requirement -- routing + tool
execution are both LLM-driven, not if/else on keywords.
"""

import json
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END

from .tools import (
    llm,
    log_interaction,
    edit_interaction,
    suggest_follow_ups,
    search_materials,
    summarize_voice_note,
)

ToolName = Literal[
    "log_interaction",
    "edit_interaction",
    "suggest_follow_ups",
    "search_materials",
    "summarize_voice_note",
]


class GraphState(TypedDict):
    user_message: str
    current_state_json: str
    intent: ToolName
    state_patch: dict
    tool_used: str
    agent_reply: str


INTENT_PROMPT = """You are routing a message from a pharma field rep to one of 5 tools.

Tools:
- log_interaction: user is describing a brand-new HCP interaction to log (has HCP name, what was discussed, etc.)
- edit_interaction: user wants to change/correct a field on an interaction already logged (e.g. "change sentiment to negative", "actually it was Dr. Lee not Dr. Smith")
- suggest_follow_ups: user is asking for suggested next steps / follow-up actions
- search_materials: user wants to find/attach a brochure, one-pager, or other material
- summarize_voice_note: user pasted a raw spoken transcript and wants it turned into a clean topics-discussed note

Current form state (may be empty if nothing logged yet): {current_state}

User message: "{message}"

Reply with ONLY the tool name, nothing else."""


def classify_intent(state: GraphState) -> GraphState:
    prompt = INTENT_PROMPT.format(
        current_state=state["current_state_json"], message=state["user_message"]
    )
    response = llm.invoke(prompt)
    intent = response.content.strip().lower()
    valid = {
        "log_interaction",
        "edit_interaction",
        "suggest_follow_ups",
        "search_materials",
        "summarize_voice_note",
    }
    # If a logged state is empty, never route to edit — fall back to log.
    if intent not in valid:
        intent = "log_interaction"
    if intent == "edit_interaction" and state["current_state_json"] in ("", "{}"):
        intent = "log_interaction"
    state["intent"] = intent
    return state


def run_log_interaction(state: GraphState) -> GraphState:
    result = log_interaction.invoke({"user_message": state["user_message"]})
    state["state_patch"] = result["state_patch"]
    state["tool_used"] = result["tool_used"]
    state["agent_reply"] = "Got it — I've logged that interaction on the left."
    return state


def run_edit_interaction(state: GraphState) -> GraphState:
    result = edit_interaction.invoke({
        "user_message": state["user_message"],
        "current_state_json": state["current_state_json"],
    })
    state["state_patch"] = result["state_patch"]
    state["tool_used"] = result["tool_used"]
    state["agent_reply"] = "Updated — changed fields are reflected on the left."
    return state


def run_suggest_follow_ups(state: GraphState) -> GraphState:
    result = suggest_follow_ups.invoke({"current_state_json": state["current_state_json"]})
    state["state_patch"] = result["state_patch"]
    state["tool_used"] = result["tool_used"]
    state["agent_reply"] = "Here are some follow-up suggestions I've added."
    return state


def run_search_materials(state: GraphState) -> GraphState:
    result = search_materials.invoke({"query": state["user_message"]})
    state["state_patch"] = result["state_patch"]
    state["tool_used"] = result["tool_used"]
    state["agent_reply"] = "Found matching materials and added them."
    return state


def run_summarize_voice_note(state: GraphState) -> GraphState:
    result = summarize_voice_note.invoke({"transcript": state["user_message"]})
    state["state_patch"] = result["state_patch"]
    state["tool_used"] = result["tool_used"]
    state["agent_reply"] = "Summarized your voice note into Topics Discussed."
    return state


def route(state: GraphState) -> str:
    return state["intent"]


def build_graph():
    graph = StateGraph(GraphState)

    graph.add_node("classify_intent", classify_intent)
    graph.add_node("log_interaction", run_log_interaction)
    graph.add_node("edit_interaction", run_edit_interaction)
    graph.add_node("suggest_follow_ups", run_suggest_follow_ups)
    graph.add_node("search_materials", run_search_materials)
    graph.add_node("summarize_voice_note", run_summarize_voice_note)

    graph.set_entry_point("classify_intent")

    graph.add_conditional_edges(
        "classify_intent",
        route,
        {
            "log_interaction": "log_interaction",
            "edit_interaction": "edit_interaction",
            "suggest_follow_ups": "suggest_follow_ups",
            "search_materials": "search_materials",
            "summarize_voice_note": "summarize_voice_note",
        },
    )

    for node in [
        "log_interaction",
        "edit_interaction",
        "suggest_follow_ups",
        "search_materials",
        "summarize_voice_note",
    ]:
        graph.add_edge(node, END)

    return graph.compile()


compiled_graph = build_graph()


def run_agent(user_message: str, current_state: dict) -> dict:
    initial: GraphState = {
        "user_message": user_message,
        "current_state_json": json.dumps(current_state) if current_state else "{}",
        "intent": "log_interaction",
        "state_patch": {},
        "tool_used": "",
        "agent_reply": "",
    }
    result = compiled_graph.invoke(initial)
    return {
        "agent_reply": result["agent_reply"],
        "state_patch": result["state_patch"],
        "tool_used": result["tool_used"],
    }
