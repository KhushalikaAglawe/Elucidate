import { candidateAPI } from "../api/candidates.js";

import {
  initializeCampaignNavigation
} from "../shared/navigation.js";

import {
  campaignURL
} from "../shared/campaign-context.js";

const $ = id => document.getElementById(id);

const zones = document.querySelector(
  '[aria-label="Batch Upload Zones"]'
);

const uploadCards = [...zones.children];

const resumeCard = uploadCards[0];
const csvCard = uploadCards[1];

const resumeInput = resumeCard.querySelector(
  'input[type="file"]'
);

const csvInput = csvCard.querySelector(
  'input[type="file"]'
);

const tableSection = document.querySelector(
  '[aria-label="Candidate Intake Records"]'
);

const tableBody = tableSection.querySelector("tbody");

const rowTemplate = tableBody.querySelector(
  "tr"
).cloneNode(true);

const modal = $("edit-modal");

const saveButton = [...modal.querySelectorAll("button")]
  .find(button =>
    button.textContent.includes("Save Constraints")
  );

let activeCampaign = null;
let selectedCandidate = null;
let busy = false;

tableBody.replaceChildren();

resumeInput.disabled = true;
csvInput.disabled = true;
const privacyNote = document.createElement("p");
privacyNote.className = "text-sm text-on-surface-muted border border-outline rounded p-3 mt-3";
privacyNote.textContent = "Demo workspace: upload synthetic resumes only. Resumes are stored as extracted text locally and sent to the configured AI provider for analysis. Salary and notice period require declared intake data.";
zones.before(privacyNote);


function createMessage(parent) {

  const element = document.createElement("p");

  element.className =
    "font-body text-body-sm text-on-surface-muted";

  parent.appendChild(element);

  return element;
}


const resumeMessage = createMessage(resumeCard);
const csvMessage = createMessage(csvCard);
const tableMessage = createMessage(tableSection);

const modalMessage = createMessage(
  modal.firstElementChild
);


function showMessage(element, text, error = false) {

  element.textContent = text;

  element.className = error
    ? "font-body text-body-sm text-status-error-text"
    : "font-body text-body-sm text-primary";
}


function replaceLabel(container, prefix, text) {

  const element = [...container.querySelectorAll("span")]
    .find(span =>
      span.textContent.trim().startsWith(prefix)
    );

  if (element) {
    element.textContent = text;
  }
}


const progress = resumeCard.querySelector(
  '[style*="width"]'
);

const progressLabel = [
  ...resumeCard.querySelectorAll("span")
].find(span =>
  span.textContent.trim().startsWith("100%")
);


function setProgress(value, label) {

  if (progress) {
    progress.style.width = `${value}%`;
  }

  if (progressLabel) {
    progressLabel.textContent = label;
  }
}


function setBusy(value) {

  busy = value;

  resumeInput.disabled = value;
  csvInput.disabled = value;

  $("campaign-select").disabled = value;
}


function formatSalary(value) {

  if (value == null) return "Unknown";

  return `₹${Number(value).toLocaleString("en-IN")}`;
}


function openCandidateModal(candidate) {

  selectedCandidate = candidate;

  $("modal-candidate-name").textContent =
    candidate.name || candidate.email || "Candidate";

  $("modal-salary").value =
    candidate.expected_salary_inr ?? "";

  $("modal-notice").value =
    candidate.notice_period_days ?? "";

  modalMessage.textContent = "";

  modal.hidden = false;
}


function renderCandidates(candidates) {

  tableBody.replaceChildren();

  const count = tableSection.querySelector(
    '[data-design-text-token="body-sm"]'
  );

  if (count) {
    count.textContent =
      `${candidates.length} candidate records`;
  }

  if (!candidates.length) {

    showMessage(
      tableMessage,
      "No candidates yet. Upload PDF or DOCX resumes."
    );

    return;
  }

  tableMessage.textContent = "";

  for (const candidate of candidates) {

    const row = rowTemplate.cloneNode(true);

    const cells = row.querySelectorAll("td");

    cells[0].querySelector("span").textContent =
      candidate.name ||
      candidate.email ||
      "Unnamed candidate";

    cells[1].querySelector("span").textContent =
      candidate.filename || "Resume";

    cells[2].querySelector("span").textContent =
      formatSalary(candidate.expected_salary_inr);

    cells[3].querySelector("span").textContent =
      candidate.notice_period_days == null
        ? "Unknown"
        : `${candidate.notice_period_days} days`;

    const badge = cells[4].firstElementChild;

    const status = candidate.intake_status;

    const style = status === "COMPLETE"
      ? "meets"
      : status === "PARTIAL"
        ? "review"
        : "unknown";

    badge.className =
      "inline-flex items-center px-gutter-sm " +
      "py-gutter-xs rounded-full border " +
      `bg-status-${style}-bg ` +
      `text-status-${style}-text ` +
      `border-status-${style}-border`;

    badge.querySelector("span").textContent =
      status;

    const edit = cells[5].querySelector("button");

    edit.removeAttribute("onclick");

    edit.addEventListener("click", () => {

      openCandidateModal(candidate);

    });

    tableBody.appendChild(row);

  }
}


async function refreshCandidates() {

  const candidates = await candidateAPI.list(
    activeCampaign.id
  );

  renderCandidates(candidates);
}


async function uploadResumes(files) {

  if (busy || !activeCampaign || !files.length) {
    return;
  }

  try {

    setBusy(true);

    if (files.length > 20) {

      throw new Error(
        "Select a maximum of 20 resumes."
      );

    }

    for (const file of files) {

      if (!/\.(pdf|docx)$/i.test(file.name)) {

        throw new Error(
          `${file.name}: Only PDF and DOCX supported.`
        );

      }

      if (file.size > 5 * 1024 * 1024) {

        throw new Error(
          `${file.name}: Maximum file size is 5 MB.`
        );

      }

    }

    setProgress(0, "Processing resumes…");

    showMessage(
      resumeMessage,
      `Uploading and extracting ${files.length} files…`
    );

    const result = await candidateAPI.uploadResumes(
      activeCampaign.id,
      files
    );

    setProgress(
      100,
      `Processed ${result.total_files} files`
    );

    replaceLabel(
      resumeCard,
      "Uploaded:",
      `Uploaded: ${result.uploaded}`
    );

    replaceLabel(
      resumeCard,
      "Duplicates:",
      `Duplicates: ${result.duplicates}`
    );

    replaceLabel(
      resumeCard,
      "Errors:",
      `Errors: ${result.failed}`
    );

    const errors = result.results
      .filter(item => item.status === "FAILED")
      .map(item =>
        `${item.filename}: ${item.reason}`
      );

    showMessage(
      resumeMessage,
      errors.length
        ? errors.join(" | ")
        : "Resume batch processed successfully.",
      errors.length > 0
    );

    await refreshCandidates();

  } catch (error) {

    setProgress(0, "Processing stopped");

    showMessage(
      resumeMessage,
      error.message,
      true
    );

  } finally {

    resumeInput.value = "";

    setBusy(false);

  }
}


async function uploadCSV(file) {

  if (busy || !activeCampaign || !file) return;

  try {

    setBusy(true);

    if (!file.name.toLowerCase().endsWith(".csv")) {

      throw new Error("Select a CSV file.");

    }

    if (file.size > 1024 * 1024) {

      throw new Error("CSV exceeds 1 MB limit.");

    }

    showMessage(
      csvMessage,
      "Matching CSV intake records…"
    );

    const result = await candidateAPI.uploadIntake(
      activeCampaign.id,
      file
    );

    replaceLabel(
      csvCard,
      "Last Sync:",
      `Last Sync: ${file.name}`
    );

    replaceLabel(
      csvCard,
      "Matched:",
      `Matched: ${result.matched}`
    );

    replaceLabel(
      csvCard,
      "Unmatched:",
      `Unmatched: ${result.needs_review}`
    );

    const rowsLabel = [...csvCard.querySelectorAll("span")]
      .find(span => /\d+ rows$/.test(
        span.textContent.trim()
      ));

    if (rowsLabel) {

      rowsLabel.textContent =
        `${result.total_rows} rows`;

    }

    const unmatched = result.results
      .filter(item => item.status === "NEEDS_REVIEW")
      .map(item =>
        `Row ${item.row}: ${item.reason}`
      );

    showMessage(
      csvMessage,
      unmatched.length
        ? unmatched.join(" | ")
        : "Candidate intake updated successfully.",
      unmatched.length > 0
    );

    await refreshCandidates();

  } catch (error) {

    showMessage(csvMessage, error.message, true);

  } finally {

    csvInput.value = "";

    setBusy(false);

  }
}


function nullableInteger(value) {

  if (!value.trim()) return null;

  const number = Number(value);

  if (!Number.isInteger(number) || number < 0) {

    throw new Error(
      "Enter a non-negative whole number."
    );

  }

  return number;
}


saveButton.removeAttribute("onclick");

saveButton.addEventListener("click", async () => {

  if (!selectedCandidate || !activeCampaign || busy) {
    return;
  }

  try {

    saveButton.disabled = true;

    setBusy(true);

    await candidateAPI.updateIntake(
      activeCampaign.id,
      selectedCandidate.id,
      {
        expected_salary_inr: nullableInteger(
          $("modal-salary").value
        ),

        notice_period_days: nullableInteger(
          $("modal-notice").value
        )
      }
    );

    modal.hidden = true;

    selectedCandidate = null;

    await refreshCandidates();

    showMessage(
      tableMessage,
      "Candidate constraints saved successfully."
    );

  } catch (error) {

    showMessage(
      modalMessage,
      error.message,
      true
    );

  } finally {

    saveButton.disabled = false;

    setBusy(false);

  }
});


resumeInput.addEventListener("change", () => {

  uploadResumes([...resumeInput.files]);

});


csvInput.addEventListener("change", () => {

  uploadCSV(csvInput.files[0]);

});


function bindDropZone(card, handler) {

  const zone = card.querySelector(
    ".border-dashed"
  );

  zone.addEventListener("dragover", event => {

    event.preventDefault();

    zone.classList.add("bg-secondary-tint");

  });

  zone.addEventListener("dragleave", () => {

    zone.classList.remove("bg-secondary-tint");

  });

  zone.addEventListener("drop", event => {

    event.preventDefault();

    zone.classList.remove("bg-secondary-tint");

    handler([...event.dataTransfer.files]);

  });
}


bindDropZone(
  resumeCard,
  uploadResumes
);

bindDropZone(
  csvCard,
  files => uploadCSV(files[0])
);


async function initialize() {

  setProgress(0, "Ready to upload");

  replaceLabel(resumeCard, "Uploaded:", "Uploaded: 0");
  replaceLabel(resumeCard, "Duplicates:", "Duplicates: 0");
  replaceLabel(resumeCard, "Errors:", "Errors: 0");

  replaceLabel(csvCard, "Last Sync:", "Last Sync: Not uploaded");
  replaceLabel(csvCard, "Matched:", "Matched: 0");
  replaceLabel(csvCard, "Unmatched:", "Unmatched: 0");

  const rowsLabel = [...csvCard.querySelectorAll("span")]
    .find(span => /\d+ rows$/.test(
      span.textContent.trim()
    ));

  if (rowsLabel) rowsLabel.textContent = "0 rows";

  try {

    activeCampaign =
      await initializeCampaignNavigation();

    await refreshCandidates();

    setBusy(false);

    const next = document.createElement("a");

    next.href = campaignURL(
      "/candidate-intelligence.html",
      activeCampaign.id
    );

    next.textContent =
      "Continue to Candidate Intelligence";

    next.className =
      "block ml-auto w-fit bg-primary " +
      "text-on-primary rounded p-gutter-md";

    document.querySelector("main").appendChild(next);

  } catch (error) {

    showMessage(
      tableMessage,
      error.message,
      true
    );

  }
}

initialize();
