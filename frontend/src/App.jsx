import { useState } from "react";
import InteractionForm from "./components/InteractionForm";
import ChatPanel from "./components/ChatPanel";
import InteractionList from "./components/InteractionList";

export default function App() {
  const [mode, setMode] = useState("form"); // "form" | "chat"

  return (
    <div className="app">
      <div className="header">
        <h1>HCP CRM — Log Interaction</h1>
      </div>

      <div className="toggle">
        <button className={mode === "form" ? "active" : ""} onClick={() => setMode("form")}>
          Structured Form
        </button>
        <button className={mode === "chat" ? "active" : ""} onClick={() => setMode("chat")}>
          Conversational Chat
        </button>
      </div>

      <div className="grid">
        {mode === "form" ? <InteractionForm /> : <ChatPanel />}
        <InteractionList />
      </div>
    </div>
  );
}
