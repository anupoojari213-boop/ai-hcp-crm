import { createSlice } from "@reduxjs/toolkit";

const initialState = {
  hcp_name: "",
  interaction_type: "Meeting",
  date: "",
  time: "",
  attendees: [],
  topics_discussed: "",
  materials_shared: [],
  samples_distributed: [],
  sentiment: "Neutral",
  outcomes: "",
  follow_up_actions: [],
  ai_suggested_follow_ups: [],
};

const interactionSlice = createSlice({
  name: "interaction",
  initialState,
  reducers: {
    // The ONLY way the form should change: an AI-produced patch merged in.
    applyPatch: (state, action) => {
      return { ...state, ...action.payload };
    },
    resetInteraction: () => initialState,
  },
});

export const { applyPatch, resetInteraction } = interactionSlice.actions;
export default interactionSlice.reducer;
