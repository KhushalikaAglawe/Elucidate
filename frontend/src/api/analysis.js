import { request } from "./client.js";

export const analysisAPI = {

  run(campaignId) {

    return request(
      `/campaigns/${campaignId}/analyze`,
      { method: "POST" }
    );

  },

  status(campaignId, jobId = null) {

    const query = jobId
      ? `?job_id=${encodeURIComponent(jobId)}`
      : "";

    return request(
      `/campaigns/${campaignId}/status${query}`
    );

  },

  recommendations(campaignId) {

    return request(
      `/campaigns/${campaignId}/recommendations`
    );

  },

  evaluation(campaignId, candidateId) {

    return request(
      `/campaigns/${campaignId}/candidates/${candidateId}/evaluation`
    );

  }

};
