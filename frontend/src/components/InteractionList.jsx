import { useEffect, useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
  fetchInteractions,
  editInteraction,
  removeInteraction,
} from "../store/interactionsSlice";

function Item({ it }) {
  const dispatch = useDispatch();
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState(it);

  const save = async () => {
    await dispatch(editInteraction({ id: it.id, payload: draft })).unwrap();
    setEditing(false);
  };

  const topics = (it.key_topics || "")
    .split(",")
    .map((t) => t.trim())
    .filter(Boolean);

  if (editing) {
    return (
      <div className="item">
        <label>Summary</label>
        <textarea value={draft.summary || ""} onChange={(e) => setDraft({ ...draft, summary: e.target.value })} />
        <div className="row2">
          <div>
            <label>Sentiment</label>
            <select value={draft.sentiment || ""} onChange={(e) => setDraft({ ...draft, sentiment: e.target.value })}>
              <option>Positive</option>
              <option>Neutral</option>
              <option>Negative</option>
            </select>
          </div>
          <div>
            <label>Follow-up</label>
            <input value={draft.follow_up || ""} onChange={(e) => setDraft({ ...draft, follow_up: e.target.value })} />
          </div>
        </div>
        <div className="actions">
          <button className="btn ghost" onClick={save}>Save</button>
          <button className="btn danger" onClick={() => setEditing(false)}>Cancel</button>
        </div>
      </div>
    );
  }

  return (
    <div className="item">
      <div className="top">
        <span className="name">#{it.id} · {it.hcp_name}</span>
        {it.sentiment && <span className={`badge ${it.sentiment}`}>{it.sentiment}</span>}
      </div>
      <div className="meta">
        {it.interaction_type}
        {it.interaction_date ? ` · ${it.interaction_date}` : ""}
        {it.products_discussed ? ` · ${it.products_discussed}` : ""}
      </div>
      <div className="summary">{it.summary || it.raw_notes}</div>
      {topics.length > 0 && (
        <div className="chips">
          {topics.map((t, i) => (
            <span className="chip" key={i}>{t}</span>
          ))}
        </div>
      )}
      {it.follow_up && <div className="meta" style={{ marginTop: 8 }}>Follow-up: {it.follow_up}</div>}
      <div className="actions">
        <button className="btn ghost" onClick={() => { setDraft(it); setEditing(true); }}>Edit</button>
        <button className="btn danger" onClick={() => dispatch(removeInteraction(it.id))}>Delete</button>
      </div>
    </div>
  );
}

export default function InteractionList() {
  const dispatch = useDispatch();
  const { items, status } = useSelector((s) => s.interactions);
  const [q, setQ] = useState("");

  useEffect(() => {
    dispatch(fetchInteractions());
  }, [dispatch]);

  return (
    <div className="card">
      <h2>Logged Interactions ({items.length})</h2>
      <div className="searchbar">
        <input
          placeholder="Search HCP, topic, product…"
          value={q}
          onChange={(e) => {
            setQ(e.target.value);
            dispatch(fetchInteractions(e.target.value));
          }}
        />
      </div>
      {status === "loading" && <div className="empty">Loading…</div>}
      {status !== "loading" && items.length === 0 && (
        <div className="empty">No interactions yet. Log one via the form or chat.</div>
      )}
      {items.map((it) => (
        <Item key={it.id} it={it} />
      ))}
    </div>
  );
}
