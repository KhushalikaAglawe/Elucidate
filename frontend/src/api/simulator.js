import { request } from "./client.js";

export const simulatorAPI = {

    getBaseline(campaignId) {
        return request(
            `/campaigns/${campaignId}/feasibility`
        );
    },

    simulate(campaignId, payload) {
        return request(
            `/campaigns/${campaignId}/simulate`,
            {
                method: "POST",
                body: payload
            }
        );
    },

    getHistory(campaignId) {
        return request(
            `/campaigns/${campaignId}/simulations`
        );
    }

};
