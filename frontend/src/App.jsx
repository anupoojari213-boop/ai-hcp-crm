import InteractionForm from "./components/InteractionForm";
import ChatPanel from "./components/ChatPanel";
import "./app.css";

export default function App() {
  return (
    <div className="app-shell">
      <div className="split-screen">
        <InteractionForm />
        <ChatPanel />
      </div>
    </div>
  );
}
