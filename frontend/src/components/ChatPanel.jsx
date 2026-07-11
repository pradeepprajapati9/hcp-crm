import { useState, useRef, useEffect } from "react";
import { useDispatch } from "react-redux";
import { sendChat } from "../api";
import { fetchInteractions } from "../store/interactionsSlice";

const WELCOME = {
  role: "bot",
  text:
    "Hi! I'm your CRM assistant. Try:\n• \"Log a meeting with Dr. Rao, discussed CardioX, he was positive about the trial data\"\n• \"Show all interactions\"\n• \"Edit interaction 1, set follow-up to send brochure\"",
};

export default function ChatPanel() {
  const dispatch = useDispatch();
  const [messages, setMessages] = useState([WELCOME]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const boxRef = useRef(null);

  useEffect(() => {
    if (boxRef.current) boxRef.current.scrollTop = boxRef.current.scrollHeight;
  }, [messages]);

  const send = async () => {
    const text = input.trim();
    if (!text || busy) return;
    setInput("");
    setMessages((m) => [...m, { role: "user", text }]);
    setBusy(true);
    try {
      const res = await sendChat(text);
      setMessages((m) => [...m, { role: "bot", text: res.reply || "(no reply)" }]);
      // Any tool call may have changed the DB — refresh the list.
      if (res.tool_calls?.length) dispatch(fetchInteractions());
    } catch (err) {
      setMessages((m) => [...m, { role: "bot", text: "Error: " + err.message }]);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="card">
      <h2>Log Interaction — Chat</h2>
      <div className="chat-box" ref={boxRef}>
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            {m.text}
          </div>
        ))}
        {busy && <div className="msg bot">…thinking</div>}
      </div>
      <div className="chat-input">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && send()}
          placeholder="Type a message…"
        />
        <button className="btn" onClick={send} disabled={busy}>
          Send
        </button>
      </div>
    </div>
  );
}
