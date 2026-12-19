import { campaignAPI } from "../api/campaigns.js";
import { candidateAPI } from "../api/candidates.js";
import { request } from "../api/client.js";

import {
  getCampaignId,
  setCampaignId,
  campaignURL
} from "../shared/campaign-context.js";

const preview = document.getElementById(
  "preview-campaigns"
);

const empty = document.getElementById(
  "live-empty-state"
);

const selector = document.getElementById(
  "campaign-select"
);

const metrics = [...document.querySelectorAll(
  '[aria-label="Key Recruitment Metrics"] article'
)];

const originalMetrics = metrics.map(card =>
  card.innerHTML
);

const originalOptions = selector.innerHTML;

const live = preview.cloneNode(true);

live.id = "live-campaigns";
live.hidden = true;

preview.after(live);

const grid = live.querySelector(
  "div.grid"
);

const template = grid.querySelector(
  "article"
).cloneNode(true);

grid.replaceChildren();

let currentMode = "preview";
let generation = 0;


function setMetric(index, value, description) {

  const card = metrics[index];

  if (!card) return;

  card.querySelector(
    '[data-design-text-token="display-md"]'
  ).textContent = value;

  card.querySelector(
    '[data-design-text-token="body-sm"]'
  ).textContent = description;
}


function formatSalary(value) {

  if (value == null) return "Not configured";

  return `₹${Number(value).toLocaleString("en-IN")}`;
}


function renderCard(campaign, candidates, evaluated) {

  const card = template.cloneNode(true);

  card.querySelector("h3").textContent =
    campaign.job_title;

  card.querySelector("header p").textContent = [
    campaign.location || "Location not configured",
    formatSalary(campaign.salary_max_inr),
    campaign.maximum_notice_days == null
      ? "Notice limit not configured"
      : `${campaign.maximum_notice_days}d notice`
  ].join(" · ");

  const badge = card.querySelector(
    'header [data-design-text-token="label-sm"]'
  );

  badge.textContent = campaign.status;

  const values = card.querySelectorAll(
    '[data-design-text-token="headline-sm"]'
  );

  values[0].textContent = candidates.length;

  values[1].textContent = evaluated;

  values[2].textContent =
    campaign.status === "READY"
      ? "Approved"
      : "Pending";

  const labels = card.querySelectorAll(
    '[data-design-text-token="label-md"]'
  );

  if (labels[1]) {
    labels[1].textContent = "Review Required";
  }

  const links = card.querySelectorAll("footer a");

  const firstPage = campaign.status === "READY"
    ? "./candidate-intelligence.html"
    : "./campaign-workspace.html";

  links[0].href = campaignURL(
    firstPage,
    campaign.id
  );

  links[0].querySelector("span").textContent =
    campaign.status === "READY"
      ? "Open Candidates"
      : "Review Criteria";

  links[1].href = campaignURL(
    "./hiring-simulator.html",
    campaign.id
  );

  for (const link of links) {

    link.addEventListener("click", () => {
      setCampaignId(campaign.id);
    });

  }

  grid.appendChild(card);
}


function styleMode(mode) {

  const activeStyle =
    "px-gutter-sm py-gutter-xs rounded-sm " +
    "bg-surface-card text-primary border " +
    "border-outline font-label text-label-md";

  const inactiveStyle =
    "px-gutter-sm py-gutter-xs rounded-sm " +
    "text-on-surface-muted hover:text-on-surface " +
    "font-label text-label-md";

  document.getElementById(
    "btn-mode-preview"
  ).className =
    mode === "preview" ? activeStyle : inactiveStyle;

  document.getElementById(
    "btn-mode-live"
  ).className =
    mode === "live" ? activeStyle : inactiveStyle;

}


async function setMode(mode) {

  currentMode = mode;

  const version = ++generation;

  styleMode(mode);

  const label = document.getElementById("conn-label");

  if (mode === "preview") {

    preview.hidden = false;
    live.hidden = true;
    empty.hidden = true;

    label.textContent = "Preview Mode — Sample Data";

    selector.innerHTML = originalOptions;

    metrics.forEach((card, index) => {

      card.innerHTML = originalMetrics[index];

    });

    return;
  }

  preview.hidden = true;
  live.hidden = true;
  empty.hidden = true;

  selector.replaceChildren();

  selector.add(new Option("Loading campaigns…", ""));

  label.textContent = "Connecting to API…";

  metrics.forEach((_, index) => {
    setMetric(index, "—", "Loading live data");
  });

  try {

    const campaigns = await campaignAPI.list();

    const results = await Promise.all(

      campaigns.map(async campaign => {

        const candidates = await candidateAPI.list(
          campaign.id
        );

        const report = await request(
          `/campaigns/${campaign.id}/recommendations`
        );

        return {
          campaign,
          candidates,
          evaluated: report.evaluated_candidates
        };

      })
    );

    if (version !== generation) return;

    const candidateCount = results.reduce(
      (sum, result) => sum + result.candidates.length,
      0
    );

    const reviewCount = results.reduce(
      (sum, result) => sum + result.evaluated,
      0
    );

    const approved = campaigns.filter(
      campaign => campaign.status === "READY"
    ).length;

    const simulationReady = results.filter(
      ({ campaign, candidates }) =>
        campaign.status === "READY" &&
        candidates.length > 0 &&
        (
          campaign.salary_max_inr != null ||
          campaign.maximum_notice_days != null
        )
    ).length;

    setMetric(
      0,
      campaigns.length,
      `${approved} approved campaigns`
    );

    setMetric(
      1,
      candidateCount,
      "Across all campaigns"
    );

    setMetric(
      2,
      reviewCount,
      "Evaluated candidates require human review"
    );

    setMetric(
      3,
      simulationReady,
      "Approved with candidates and limits"
    );

    selector.replaceChildren();

    for (const campaign of campaigns) {

      selector.add(new Option(
        campaign.job_title,
        campaign.id
      ));

    }

    const activeId = getCampaignId();

    if (campaigns.some(c => c.id === activeId)) {

      selector.value = activeId;

    } else if (campaigns.length && activeId == null &&
        !new URLSearchParams(location.search).has("campaign_id")) {
      selector.value = campaigns[0].id;
    } else {
      selector.add(new Option("Select a campaign", ""));
      selector.value = "";
      setCampaignId(null);

    }

    if (selector.value) {
      setCampaignId(selector.value);
    }

    grid.replaceChildren();

    for (const result of results) {

      renderCard(
        result.campaign,
        result.candidates,
        result.evaluated
      );

    }

    live.querySelector(
      '[data-design-text-token="body-sm"]'
    ).textContent =
      `Showing ${campaigns.length} campaigns`;

    label.textContent = "Live API Connected";

    if (campaigns.length) {

      live.hidden = false;

    } else {

      empty.hidden = false;

      empty.querySelector("h2").textContent =
        "No campaigns yet";

      empty.querySelector("p").textContent =
        "Create your first recruitment campaign.";

      selector.add(new Option("No campaigns", ""));
    }

  } catch (error) {

    if (version !== generation) return;

    label.textContent = "Live Data Unavailable";

    empty.hidden = false;

    empty.querySelector("h2").textContent =
      "Unable to load live campaigns";

    empty.querySelector("p").textContent =
      error.message;

    selector.replaceChildren();

    selector.add(new Option("Unavailable", ""));

    metrics.forEach((_, index) => {
      setMetric(index, "—", "Live data unavailable");
    });

    console.error(error);

  }
}


selector.addEventListener("change", () => {

  if (currentMode === "live") {

    setCampaignId(selector.value);

  }

});


document.querySelectorAll("a").forEach(link => {

  if (link.textContent.includes("Create Campaign")) {

    link.href = "/campaign-workspace.html?new=1";

  }

});


window.setMode = setMode;

setMode("live");
