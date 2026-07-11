const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000";

export async function sendChatMessage(message, currentState) {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, current_state: currentState }),
  });
  if (!res.ok) throw new Error(`Chat request failed: ${res.status}`);
  return res.json();
}

export async function saveInteraction(state) {
  const res = await fetch(`${API_BASE}/interactions`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ state }),
  });
  if (!res.ok) throw new Error(`Save request failed: ${res.status}`);
  return res.json();
}
