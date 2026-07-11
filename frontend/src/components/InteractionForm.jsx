import { useSelector, useDispatch } from "react-redux";
import { applyPatch } from "../redux/interactionSlice";

const SENTIMENTS = ["Positive", "Neutral", "Negative"];

export default function InteractionForm() {
  const state = useSelector((s) => s.interaction);
  const dispatch = useDispatch();

  const toggleFollowUp = (text) => {
    dispatch(
      applyPatch({
        follow_up_actions: [...state.follow_up_actions, text],
        ai_suggested_follow_ups: state.ai_suggested_follow_ups.filter(
          (f) => f !== text
        ),
      })
    );
  };

  return (
    <div className="panel form-panel">
      <h2 className="panel-title">Log HCP Interaction</h2>
      <div className="form-scroll">
        <section className="form-section">
          <h3>Interaction Details</h3>

          <div className="field-row">
            <div className="field">
              <label>HCP Name</label>
              <input value={state.hcp_name} readOnly placeholder="Search or select HCP..." />
            </div>
            <div className="field">
              <label>Interaction Type</label>
              <input value={state.interaction_type} readOnly />
            </div>
          </div>

          <div className="field-row">
            <div className="field">
              <label>Date</label>
              <input value={state.date} readOnly placeholder="DD-MM-YYYY" />
            </div>
            <div className="field">
              <label>Time</label>
              <input value={state.time} readOnly placeholder="--:--" />
            </div>
          </div>

          <div className="field">
            <label>Attendees</label>
            <input
              value={state.attendees.join(", ")}
              readOnly
              placeholder="Enter names or search..."
            />
          </div>

          <div className="field">
            <label>Topics Discussed</label>
            <textarea
              value={state.topics_discussed}
              readOnly
              placeholder="Enter key discussion points..."
              rows={4}
            />
          </div>

          <div className="field">
            <label>Materials Shared</label>
            <div className="chip-list">
              {state.materials_shared.length === 0 && (
                <span className="empty-hint">No materials added</span>
              )}
              {state.materials_shared.map((m) => (
                <span className="chip" key={m.id}>{m.name}</span>
              ))}
            </div>
          </div>

          <div className="field">
            <label>Samples Distributed</label>
            <div className="chip-list">
              {state.samples_distributed.length === 0 && (
                <span className="empty-hint">No samples added</span>
              )}
              {state.samples_distributed.map((s) => (
                <span className="chip" key={s.id}>{s.name} x{s.quantity}</span>
              ))}
            </div>
          </div>

          <div className="field">
            <label>Observed / Inferred HCP Sentiment</label>
            <div className="sentiment-row">
              {SENTIMENTS.map((s) => (
                <label key={s} className={`sentiment-pill ${state.sentiment === s ? "active " + s.toLowerCase() : ""}`}>
                  <input
                    type="radio"
                    name="sentiment"
                    checked={state.sentiment === s}
                    readOnly
                  />
                  {s}
                </label>
              ))}
            </div>
          </div>

          <div className="field">
            <label>Outcomes</label>
            <textarea
              value={state.outcomes}
              readOnly
              placeholder="Key outcomes or agreements..."
              rows={2}
            />
          </div>

          <div className="field">
            <label>Follow-up Actions</label>
            <textarea
              value={state.follow_up_actions.join("\n")}
              readOnly
              placeholder="Enter next steps or tasks..."
              rows={2}
            />
          </div>

          {state.ai_suggested_follow_ups.length > 0 && (
            <div className="field ai-suggestions">
              <label>AI Suggested Follow-ups</label>
              {state.ai_suggested_follow_ups.map((f) => (
                <button className="suggestion-chip" key={f} onClick={() => toggleFollowUp(f)}>
                  + {f}
                </button>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
