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

  const params = new URLSearchParams(location.search);
  const explicit = params.has("campaign_id");
  const newMode = params.get("new") === "1";
  const requested = getCampaignId();
  const campaign = newMode ? null :
    campaigns.find(item => item.id === requested) ||
    (explicit ? null : requested ? null : campaigns[0]);

  for (const link of document.querySelectorAll("header a")) {
    if (link.textContent.includes("Create Campaign")) {
      link.href = "/campaign-workspace.html?new=1";
    }
  }

  selector.addEventListener("change", () => {
    if (!selector.value) return;
    setCampaignId(selector.value);
    location.href = campaignURL(location.pathname, selector.value);
  });

  if (!campaign) {
    selector.add(new Option(newMode ? "New campaign" :
      campaigns.length ? "Select a campaign" : "No campaigns", ""));
    selector.value = "";
    setCampaignId(null);
    if (newMode) return null;
    throw new Error(campaigns.length ?
      "Campaign not found. Select a valid campaign from the sidebar." :
      "Create a hiring campaign first.");
  }

  selector.value = campaign.id;
  setCampaignId(campaign.id);
  for (const link of document.querySelectorAll("#app-sidebar a")) {
    const path = link.getAttribute("href");
    if (path && /^(?:\/|\.\/)?[a-z-]+\.html$/.test(path)) {
      link.href = campaignURL(path, campaign.id);
    }
  }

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
