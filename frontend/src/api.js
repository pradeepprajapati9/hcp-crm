import axios from "axios";

const api = axios.create({ baseURL: "/api" });

export const listInteractions = (q = "") =>
  api.get("/interactions", { params: q ? { q } : {} }).then((r) => r.data);

export const createInteraction = (payload) =>
  api.post("/interactions", payload).then((r) => r.data);

export const updateInteraction = (id, payload) =>
  api.put(`/interactions/${id}`, payload).then((r) => r.data);

export const deleteInteraction = (id) =>
  api.delete(`/interactions/${id}`).then((r) => r.data);

export const sendChat = (message) =>
  api.post("/chat", { message }).then((r) => r.data);

export default api;
