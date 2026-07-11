import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";
import * as apiClient from "../api";

export const fetchInteractions = createAsyncThunk(
  "interactions/fetch",
  async (q = "") => await apiClient.listInteractions(q)
);

export const addInteraction = createAsyncThunk(
  "interactions/add",
  async (payload) => await apiClient.createInteraction(payload)
);

export const editInteraction = createAsyncThunk(
  "interactions/edit",
  async ({ id, payload }) => await apiClient.updateInteraction(id, payload)
);

export const removeInteraction = createAsyncThunk(
  "interactions/remove",
  async (id) => {
    await apiClient.deleteInteraction(id);
    return id;
  }
);

const slice = createSlice({
  name: "interactions",
  initialState: { items: [], status: "idle", error: null },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (s) => {
        s.status = "loading";
      })
      .addCase(fetchInteractions.fulfilled, (s, a) => {
        s.status = "idle";
        s.items = a.payload;
      })
      .addCase(fetchInteractions.rejected, (s, a) => {
        s.status = "error";
        s.error = a.error.message;
      })
      .addCase(addInteraction.fulfilled, (s, a) => {
        s.items.unshift(a.payload);
      })
      .addCase(editInteraction.fulfilled, (s, a) => {
        const i = s.items.findIndex((x) => x.id === a.payload.id);
        if (i !== -1) s.items[i] = a.payload;
      })
      .addCase(removeInteraction.fulfilled, (s, a) => {
        s.items = s.items.filter((x) => x.id !== a.payload);
      });
  },
});

export default slice.reducer;
