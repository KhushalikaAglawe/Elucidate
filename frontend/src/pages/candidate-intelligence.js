import { analysisAPI } from "../api/analysis.js";
import { candidateAPI } from "../api/candidates.js";
import { request } from "../api/client.js";

import {
  initializeCampaignNavigation
} from "../shared/navigation.js";

const $ = id => document.getElementById(id);

const controls = document.querySelector(
  '[aria-label="Campaign Analysis Controls"]'
);

const runButton = controls.querySelector("button");

const table = document.querySelector(
  '[aria-label="Candidate Comparison Table"]'
);

const tbody = table.querySelector("tbody");

const template = tbody.querySelector("tr")
  .cloneNode(true);

const drawer = $("evidence-drawer");

const evidenceHeading = drawer.querySelector("h3");

const evidenceSection = evidenceHeading.parentElement;

let campaign = null;
let candidates = [];
let recommendations = [];
let feasibility = [];

let polling = false;
let inspectionVersion = 0;

tbody.replaceChildren();

drawer.hidden = true;

runButton.disabled = true;


function element(tag, className, text) {

  const node = document.createElement(tag);

  node.className = className;

  if (text != null) {
    node.textContent = text;
  }

  return node;
}


const message = element(
  "p",
  "font-body text-body-sm text-on-surface-muted p-gutter-md",
  ""
);

table.appendChild(message);


function notify(text, error = false) {

  message.textContent = text;

  message.className = error
    ? "font-body text-body-sm text-status-error-text p-gutter-md"
    : "font-body text-body-sm text-primary p-gutter-md";
}


function percentage(value) {

  return value == null ? "Unknown" : `${value}%`;
}


function feasibilityLabel(status) {

  return {
    WITHIN_LIMITS: "Within Limits",
    OUTSIDE_LIMITS: "Outside Limits",
    UNKNOWN: "Unknown",
    NOT_CONFIGURED: "Not Configured"
  }[status] || "Unknown";
}


function setProgress(job) {

  const total = job.total_candidates || 0;

  const processed =
    (job.completed_count || 0) +
    (job.failed_count || 0);

  if (processed > total) {
    $("batch-progress-bar").style.width = "0%";
    $("batch-progress-text").textContent =
      "Previous batch has inconsistent counters. Candidate evaluations are shown separately.";
    return;
  }

  const percent = total
    ? Math.round(processed / total * 100)
    : 0;

  $("batch-progress-bar").style.width =
    `${percent}%`;

  $("batch-progress-text").textContent =
    `Last batch: ${processed} / ${total} processed (${percent}%)` +
    ` · ${job.completed_count || 0} completed` +
    ` · ${job.failed_count || 0} failed` +
    ` · ${job.status}`;
}


function changeBadge(cell, text, style) {

  const badge = cell.firstElementChild;

  badge.className =
    "inline-flex items-center rounded-full " +
    "border px-gutter-sm py-gutter-xs " +
    `bg-status-${style}-bg ` +
    `text-status-${style}-text ` +
    `border-status-${style}-border`;

  badge.querySelector("span").textContent = text;
}


async function openEvidence(candidate, evaluation, business) {

  const version = ++inspectionVersion;

  $("drawer-name").textContent =
    candidate.name || "Candidate";

  $("drawer-email").textContent =
    candidate.email || "Email unknown";

  $("drawer-file").textContent =
    candidate.filename || "Resume";

  $("drawer-tech").textContent =
    percentage(evaluation?.technical_score);

  $("drawer-evidence").textContent =
    percentage(evaluation?.evidence_coverage);

  $("drawer-feasibility").textContent =
    feasibilityLabel(business?.status);

  $("drawer-feasibility").className =
    "font-headline text-headline-sm text-on-surface mt-gutter-xs";

  evidenceSection.replaceChildren(
    evidenceHeading,
    element(
      "p",
      "text-body-sm text-on-surface-muted",
      "Loading evidence…"
    )
  );

  fillHighlight("Key Strengths", []);
  fillHighlight("Transferable Skills", []);
  fillHighlight("Missing Information", []);

  drawer.hidden = false;

  if (!evaluation) {

    evidenceSection.replaceChildren(
      evidenceHeading,
      element(
        "p",
        "text-body-sm text-on-surface-muted",
        "No current evaluation available. Run batch analysis first."
      )
    );

    return;
  }

  try {

    const detail = await analysisAPI.evaluation(
      campaign.id,
      candidate.id
    );

    if (version !== inspectionVersion) return;

    evidenceSection.replaceChildren(evidenceHeading);

    for (const finding of detail.criterion_findings || []) {

      const card = element(
        "div",
        "rounded border border-outline " +
        "bg-surface-card p-gutter-md " +
        "flex flex-col gap-gutter-sm"
      );

      card.append(
        element(
          "h4",
          "font-headline text-headline-sm text-on-surface",
          finding.criterion_name
        )
      );

      card.append(
        element(
          "p",
          "font-label text-label-md text-primary",
          finding.status.replaceAll("_", " ")
        )
      );

      const matching = (detail.evidence || [])
        .filter(item =>
          item.criterion_id === finding.criterion_id
        );

      for (const source of matching) {

        card.append(
          element(
            "blockquote",
            "border-l-2 border-primary pl-gutter-sm " +
            "font-body text-body-sm text-on-surface-muted",
            source.original_excerpt
          )
        );

        const location = source.page_number == null
          ? "DOCX extracted text"
          : `Page ${source.page_number}`;

        card.append(
          element(
            "p",
            "font-label text-label-md text-primary",
            `${source.validation_status} source match · ` +
            `${location} · characters ` +
            `${source.start_char}–${source.end_char}`
          )
        );

      }

      if (!matching.length) {

        card.append(
          element(
            "p",
            "text-body-sm text-on-surface-muted",
            "No verified supporting excerpt. " +
            "Recruiter clarification may be required."
          )
        );

      }

      evidenceSection.appendChild(card);

    }

    fillHighlight(
      "Key Strengths",
      detail.strengths || []
    );

    fillHighlight(
      "Transferable Skills",
      detail.transferable_skills || []
    );

    fillHighlight(
      "Missing Information",
      [
        ...(detail.missing_information || []),
        ...(business?.missing_information || [])
      ]
    );

    evidenceSection.append(
      element(
        "p",
        "font-body text-body-sm text-on-surface-muted",
        detail.summary
      )
    );

  } catch (error) {

    if (version !== inspectionVersion) return;

    evidenceSection.replaceChildren(
      evidenceHeading,
      element(
        "p",
        "text-status-error-text text-body-sm",
        error.message
      )
    );

  }
}


function fillHighlight(title, values) {

  const heading = [...drawer.querySelectorAll("h4")]
    .find(item => item.textContent.startsWith(title));

  const list = heading?.parentElement.querySelector("ul")
    || heading?.parentElement.parentElement.querySelector("ul");

  if (!list) return;

  list.replaceChildren();

  if (!values.length) {

    list.append(
      element("li", "", "No items recorded")
    );

    return;
  }

  for (const value of values) {

    list.append(
      element("li", "", value)
    );

  }
}


function renderCandidates() {

  tbody.replaceChildren();

  const scores = new Map(
    recommendations.map(item => [
      item.candidate_id,
      item
    ])
  );

  const constraints = new Map(
    feasibility.map(item => [
      item.candidate_id,
      item
    ])
  );

  const sorted = [...candidates].sort((a, b) =>

    (scores.get(b.id)?.documented_support ?? -1) -
    (scores.get(a.id)?.documented_support ?? -1)

  );

  for (const candidate of sorted) {

    const score = scores.get(candidate.id);

    const business = constraints.get(candidate.id);

    const row = template.cloneNode(true);

    row.removeAttribute("onclick");

    const cells = row.querySelectorAll("td");

    const identity = cells[0].querySelectorAll("span");

    identity[0].textContent =
      candidate.name || "Candidate";

    identity[1].textContent =
      candidate.email || "Email unknown";

    cells[1].querySelector("span").textContent =
      percentage(score?.technical_score);
    if (score) {
      cells[1].appendChild(element("p", "text-xs text-on-surface-muted mt-1",
        "Documented support: " + percentage(score.documented_support)));
      const supported = (score.strengths || []).slice(0, 3).join(", ");
      const missing = (score.criterion_findings || [])
        .filter(item => item.is_required && item.status !== "DEMONSTRATED")
        .map(item => item.criterion_name).join(", ");
      cells[0].appendChild(element("p", "text-xs text-primary mt-2",
        supported ? "Documented: " + supported : "No direct demonstrated criteria"));
      cells[0].appendChild(element("p", "text-xs text-on-surface-muted mt-1",
        missing ? "Required review: " + missing : "Check required evidence in Inspect"));
    }

    const bar = cells[1].querySelector(
      '[style*="width"]'
    );

    if (bar) {

      bar.style.width =
        `${score?.technical_score ?? 0}%`;

    }

    cells[2].querySelector("span").textContent =
      percentage(score?.evidence_coverage);

    const businessStatus = business?.status;

    const style = businessStatus === "WITHIN_LIMITS"
      ? "meets"
      : businessStatus === "OUTSIDE_LIMITS"
        ? "error"
        : "unknown";

    changeBadge(
      cells[3],
      feasibilityLabel(businessStatus),
      style
    );

    cells[4].querySelector("span").textContent =
      score ? candidate.analysis_status : candidate.analysis_status === "COMPLETED" ? "NOT EVALUATED" : candidate.analysis_status;

    changeBadge(
      cells[5],
      score ? "Required" : "Pending Analysis",
      "review"
    );

    const inspect = element(
      "button",
      "font-label text-label-lg text-primary",
      "Inspect"
    );

    inspect.type = "button";

    inspect.addEventListener("click", event => {

      event.stopPropagation();

      openEvidence(candidate, score, business);

    });

    cells[6].replaceChildren(inspect);

    row.addEventListener("click", () => {

      openEvidence(candidate, score, business);

    });

    tbody.appendChild(row);

  }

  if (!sorted.length) {

    notify("No candidates uploaded for this campaign.");

  }
}


async function loadResults() {

  const [candidateData, analysisData, businessData] =
    await Promise.all([

      candidateAPI.list(campaign.id),

      analysisAPI.recommendations(campaign.id),

      request(`/campaigns/${campaign.id}/feasibility`)

    ]);

  candidates = candidateData;

  recommendations = analysisData.candidates || [];

  feasibility = businessData.candidates || [];

  renderCandidates();
  if (candidates.length) notify(`${recommendations.length} / ${candidates.length} evaluated for criteria v${campaign.criteria_version}. Sorted by documented support (fit × coverage). Human review required.`);
}


async function pollJob(jobId) {

  if (polling) return;

  polling = true;

  runButton.disabled = true;

  $("campaign-select").disabled = true;

  try {

    while (true) {

      const status = await analysisAPI.status(
        campaign.id,
        jobId
      );

      setProgress(status);

      await loadResults();

      if (
        !["PROCESSING", "PENDING"].includes(
          status.status
        )
      ) {

        notify(
          status.status === "COMPLETED"
            ? "Batch analysis completed. Recruiter review required."
            : `Analysis ${status.status}: ` +
              (status.error_message || "Review failed candidates."),
          status.status !== "COMPLETED"
        );

        break;
      }

      await new Promise(resolve =>
        setTimeout(resolve, 2500)
      );

    }

  } catch (error) {

    notify(error.message, true);

  } finally {

    polling = false;

    runButton.disabled =
      campaign.status !== "READY" || !candidates.length;

    $("campaign-select").disabled = false;

  }
}


runButton.removeAttribute("onclick");

runButton.addEventListener("click", async () => {

  if (!campaign || polling) return;

  runButton.disabled = true;

  try {

    notify("Starting Groq batch analysis…");

    drawer.hidden = true;
    inspectionVersion++;

    const job = await analysisAPI.run(
      campaign.id
    );

    setProgress(job);

    await pollJob(job.job_id);

  } catch (error) {

    notify(error.message, true);

    runButton.disabled = false;

  }
});


async function initialize() {

  $("batch-progress-bar").style.width = "0%";

  $("batch-progress-text").textContent =
    "Loading analysis status…";

  try {

    campaign = await initializeCampaignNavigation();

    controls.querySelector("h2").textContent =
      `${campaign.job_title} · ${campaign.location || "Location unknown"}`;

    const salary = campaign.salary_max_inr == null
      ? "Budget not configured"
      : `₹${campaign.salary_max_inr.toLocaleString("en-IN")}`;

    const notice = campaign.maximum_notice_days == null
      ? "Notice not configured"
      : `${campaign.maximum_notice_days} days`;

    controls.querySelector(
      '[data-design-text-token="label-sm"]'
    ).textContent = `${salary} · ${notice}`;

    await loadResults();

    if (campaign.status !== "READY") {

      notify(
        "Approve the campaign's criteria before running analysis."
      );

    }

    runButton.disabled =
      campaign.status !== "READY" || !candidates.length;

    try {

      const status = await analysisAPI.status(
        campaign.id
      );

      setProgress(status);

      if (
        ["PROCESSING", "PENDING"].includes(status.status)
      ) {

        await pollJob(status.job_id);

      }

    } catch (error) {

      if (error.message === "Analysis not started") {

        $("batch-progress-text").textContent =
          "Analysis has not started";

      } else {

        $("batch-progress-text").textContent =
          "Analysis status unavailable";

        notify(error.message, true);

      }

    }

  } catch (error) {

    notify(error.message, true);

  }
}

initialize();
