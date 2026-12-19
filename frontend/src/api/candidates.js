import { request } from "./client.js";

export const candidateAPI = {

  list(id) {
    return request(`/campaigns/${id}/candidates`);
  },

  uploadResumes(id, files) {

    const form = new FormData();

    for (const file of files) {
      form.append("files", file);
    }

    return request(`/campaigns/${id}/resumes`, {
      method: "POST",
      body: form
    });
  },

  uploadIntake(id, file) {

    const form = new FormData();

    form.append("file", file);

    return request(`/campaigns/${id}/intake`, {
      method: "POST",
      body: form
    });
  },

  updateIntake(id, candidateId, payload) {

    return request(
      `/campaigns/${id}/candidates/${candidateId}/intake`,
      {
        method: "PATCH",
        body: payload
      }
    );
  }

};
