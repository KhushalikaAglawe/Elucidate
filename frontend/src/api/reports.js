import { request } from "./client.js";

export const reportsAPI = {

    getBrief(campaignId) {
        return request(
            `/campaigns/${campaignId}/brief`
        );
    },

    getPlatforms(campaignId) {
        return request(
            `/campaigns/${campaignId}/platforms`
        );
    },

    generateJobPost(campaignId, payload) {
        return request(
            `/campaigns/${campaignId}/job-post`,
            {
                method: "POST",
                body: payload
            }
        );
    },

    getJobPost(campaignId) {
        return request(
            `/campaigns/${campaignId}/job-post`
        );
    }
};
