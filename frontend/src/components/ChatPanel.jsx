import { useState, useRef, useEffect } from "react";
import { useSelector, useDispatch } from "react-redux";
import { addMessage, setLoading } from "../redux/chatSlice";
import { applyPatch } from "../redux/interactionSlice";
import { sendChatMessage } from "../api";

export default function ChatPanel() {
  const [input, setInput] = useState("");
  const { messages, isLoading } = useSelector((s) => s.chat);
  const interactionState = useSelector((s) => s.interaction);
  const dispatch = useDispatch();
  const scrollRef = useRef(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  const handleSend = async () => {
    const text = input.trim();
    if (!text || isLoading) return;

    dispatch(addMessage({ role: "user", text }));
    setInput("");
    dispatch(setLoading(true));

    try {
      const { agent_reply, state_patch, tool_used } = await sendChatMessage(
        text,
        interactionState
      );
      dispatch(applyPatch(state_patch));
      dispatch(
        addMessage({
          role: "assistant",
          text: agent_reply,
          tool: tool_used,
        })
      );
    } catch (err) {
      dispatch(
        addMessage({
          role: "assistant",
          text: "Something went wrong reaching the agent. Check that the backend is running.",
        })
      );
    } finally {
      dispatch(setLoading(false));
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="panel chat-panel">
      <div className="chat-header">
        <span className="ai-dot" />
        <div>
          <div className="panel-title">AI Assistant</div>
          <div className="panel-subtitle">Log interaction via chat</div>
        </div>
      </div>

      <div className="chat-scroll" ref={scrollRef}>
        {messages.map((m, i) => (
          <div key={i} className={`chat-bubble ${m.role}`}>
            {m.text}
            {m.tool && <div className="tool-tag">tool: {m.tool}</div>}
          </div>
        ))}
        {isLoading && <div className="chat-bubble assistant thinking">Thinking…</div>}
      </div>

      <div className="chat-input-row">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Describe interaction..."
          disabled={isLoading}
        />
        <button onClick={handleSend} disabled={isLoading}>
          Log
        </button>
      </div>
    </div>
  );
}
