import { campaignAPI } from "../api/campaigns.js";

import {
  getCampaignId,
  setCampaignId,
  campaignURL
} from "./campaign-context.js";


export async function initializeCampaignNavigation() {

  const selector = document.getElementById(
    "campaign-select"
  );

  const campaigns = await campaignAPI.list();

  selector.replaceChildren();

  for (const campaign of campaigns) {

    selector.add(new Option(
      campaign.job_title,
      campaign.id
    ));

  }

  if (!campaigns.length) {

    selector.add(new Option("No campaigns", ""));

    throw new Error(
      "Create a hiring campaign first."
    );

  }

  const campaign = campaigns.find(
    item => item.id === getCampaignId()
  ) || campaigns[0];

  selector.value = campaign.id;

  setCampaignId(campaign.id);

  selector.addEventListener("change", () => {

    setCampaignId(selector.value);

    location.href = campaignURL(
      location.pathname,
      selector.value
    );

  });

  const mode = document.querySelector(
    '[aria-label="Data source mode"]'
  );

  if (mode) {
    mode.textContent = "Live API";
  }

  document.querySelectorAll(
    "#app-sidebar span"
  ).forEach(span => {

    if (span.textContent.trim() === "Preview Mode") {
      span.textContent = "Live API Connected";
    }

  });

  return campaign;
}
