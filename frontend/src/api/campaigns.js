import { request } from "./client.js";

export const campaignAPI = {

  list() {
    return request("/campaigns");
  },

  get(id) {
    return request(`/campaigns/${id}`);
  },

  create(payload) {
    return request("/campaigns", {
      method: "POST",
      body: payload
    });
  },

  analyzeJD(id) {
    return request(`/campaigns/${id}/analyze-jd`, {
      method: "POST"
    });
  },

  criteria(id) {
    return request(`/campaigns/${id}/criteria`);
  },

  approveCriteria(id, payload) {
    return request(`/campaigns/${id}/criteria`, {
      method: "PUT",
      body: payload
    });
  }

};
