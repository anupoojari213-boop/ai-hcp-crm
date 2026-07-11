"""
Shared state schema for the HCP Log Interaction screen.
This is the SINGLE source of truth. Frontend Redux state mirrors this shape exactly.
Every LangGraph tool reads/writes a subset of these fields and returns a PARTIAL patch
(not the whole object) so unrelated fields are never clobbered.
"""

from typing import TypedDict, List, Optional, Literal
from typing_extensions import NotRequired


class Material(TypedDict):
    id: str
    name: str


class Sample(TypedDict):
    id: str
    name: str
    quantity: int


class InteractionState(TypedDict):
    hcp_name: NotRequired[str]
    interaction_type: NotRequired[Literal["Meeting", "Call", "Email", "Conference"]]
    date: NotRequired[str]          # ISO format YYYY-MM-DD
    time: NotRequired[str]          # HH:MM
    attendees: NotRequired[List[str]]
    topics_discussed: NotRequired[str]
    materials_shared: NotRequired[List[Material]]
    samples_distributed: NotRequired[List[Sample]]
    sentiment: NotRequired[Literal["Positive", "Neutral", "Negative"]]
    outcomes: NotRequired[str]
    follow_up_actions: NotRequired[List[str]]
    ai_suggested_follow_ups: NotRequired[List[str]]


class ChatRequest(TypedDict):
    message: str
    current_state: InteractionState


class ChatResponse(TypedDict):
    agent_reply: str
    state_patch: InteractionState
    tool_used: str
