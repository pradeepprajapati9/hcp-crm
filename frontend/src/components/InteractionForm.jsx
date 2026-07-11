import { useState } from "react";
import { useDispatch } from "react-redux";
import { addInteraction } from "../store/interactionsSlice";

const EMPTY = {
  hcp_name: "",
  interaction_type: "Meeting",
  interaction_date: "",
  products_discussed: "",
  sentiment: "",
  follow_up: "",
  raw_notes: "",
};

export default function InteractionForm() {
  const dispatch = useDispatch();
  const [form, setForm] = useState(EMPTY);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState("");

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    if (!form.hcp_name.trim()) return;
    setSaving(true);
    setMsg("");
    try {
      await dispatch(addInteraction(form)).unwrap();
      setForm(EMPTY);
      setMsg("Saved. AI filled summary, sentiment & topics from your notes.");
    } catch (err) {
      setMsg("Error: " + err.message);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="card">
      <h2>Log Interaction — Form</h2>
      <form onSubmit={submit}>
        <label>HCP name *</label>
        <input value={form.hcp_name} onChange={set("hcp_name")} placeholder="Dr. Meera Sharma" />

        <div className="row2">
          <div>
            <label>Type</label>
            <select value={form.interaction_type} onChange={set("interaction_type")}>
              <option>Meeting</option>
              <option>Call</option>
              <option>Email</option>
              <option>Conference</option>
            </select>
          </div>
          <div>
            <label>Date</label>
            <input type="date" value={form.interaction_date} onChange={set("interaction_date")} />
          </div>
        </div>

        <label>Products discussed</label>
        <input value={form.products_discussed} onChange={set("products_discussed")} placeholder="Optional — AI can extract this" />

        <label>Raw notes</label>
        <textarea
          value={form.raw_notes}
          onChange={set("raw_notes")}
          placeholder="Describe the meeting freely. AI will summarize + extract entities on save."
        />

        <div className="row2">
          <div>
            <label>Sentiment (optional)</label>
            <select value={form.sentiment} onChange={set("sentiment")}>
              <option value="">Let AI decide</option>
              <option>Positive</option>
              <option>Neutral</option>
              <option>Negative</option>
            </select>
          </div>
          <div>
            <label>Follow-up (optional)</label>
            <input value={form.follow_up} onChange={set("follow_up")} placeholder="Optional" />
          </div>
        </div>

        <button className="btn" disabled={saving}>
          {saving ? "Saving…" : "Log Interaction"}
        </button>
        {msg && <p className="meta" style={{ marginTop: 10 }}>{msg}</p>}
      </form>
    </div>
  );
}
