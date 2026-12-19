import { request } from "../api/client.js";
import { initializeCampaignNavigation } from "../shared/navigation.js";
import { setCampaignId } from "../shared/campaign-context.js";

const $ = id => document.getElementById(id);

const formSection = document.querySelector(
    '[aria-label="Job Description and Constraints"]'
);

const panel = document.querySelector(
    '[aria-label="AI-Extracted Criteria Review"]'
);

const generateButton = formSection.querySelector("button");

const message = document.createElement("p");
message.className = "text-sm text-on-surface-muted mt-3";

formSection.appendChild(message);

let campaign = null;
let criteria = [];

const fields = [
    "job-title",
    "job-location",
    "employment-type",
    "min-salary",
    "max-salary",
    "notice-period",
    "job-description"
];

function setStatus(status) {

    $("campaign-status-pill").textContent =
        status || "DRAFT";
}

function showMessage(text, isError = false) {

    message.textContent = text;

    message.className = isError
        ? "text-sm text-red-700 mt-3"
        : "text-sm text-primary mt-3";
}

function isApproved() {

    return campaign?.status === "READY" ||
           campaign?.criteria_approved === true;
}

function configureCreateButton() {

    const links = document.querySelectorAll("header a");

    for (const link of links) {

        if (link.textContent.includes("Create Campaign")) {
            link.href = "/campaign-workspace.html?new=1";
        }
    }
}

function renderEmpty(text) {

    const heading = panel.firstElementChild;

    panel.replaceChildren(heading);

    const placeholder = document.createElement("p");

    placeholder.className =
        "text-on-surface-muted py-5";

    placeholder.textContent = text;

    panel.appendChild(placeholder);
}

function fillCampaign(data) {

    campaign = data;

    $("job-title").value = data.job_title ?? "";
    $("job-location").value = data.location ?? "";

    $("employment-type").value =
        data.employment_type ?? "Full-time";

    $("min-salary").value =
        data.salary_min_inr ?? "";

    $("max-salary").value =
        data.salary_max_inr ?? "";

    $("notice-period").value =
        data.maximum_notice_days ?? "";

    $("job-description").value =
        data.job_description ?? "";

    for (const id of fields) {

        const field = $(id);

        if (field.tagName === "SELECT") {
            field.disabled = true;
        } else {
            field.readOnly = true;
        }
    }

    setStatus(data.status);
}

function resetForm() {

    campaign = null;
    criteria = [];

    for (const id of fields) {

        const field = $(id);

        field.disabled = false;
        field.readOnly = false;

        if (id !== "employment-type") {
            field.value = "";
        }
    }

    $("employment-type").value = "Full-time";

    setStatus("DRAFT");

    renderEmpty("Enter a job description to generate criteria.");
}

function optionalNumber(id) {

    const value = $(id).value
        .replace(/[₹,\s]/g, "")
        .trim();

    if (!value) return null;

    const number = Number(value);

    if (!Number.isFinite(number) || number < 0) {
        throw new Error("Enter valid salary and notice values.");
    }

    return number;
}

async function createCampaign() {

    const title = $("job-title").value.trim();
    const jd = $("job-description").value.trim();

    if (!title || !jd) {
        throw new Error(
            "Job title and job description are required."
        );
    }

    const minSalary = optionalNumber("min-salary");
    const maxSalary = optionalNumber("max-salary");
    const notice = optionalNumber("notice-period");

    if (
        minSalary !== null &&
        maxSalary !== null &&
        minSalary > maxSalary
    ) {
        throw new Error(
            "Minimum salary cannot exceed maximum salary."
        );
    }

    const payload = {
        job_title: title,
        location: $("job-location").value.trim() || null,
        job_description: jd,
        salary_min_inr: minSalary,
        salary_max_inr: maxSalary,
        maximum_notice_days: notice
    };

    const result = await request("/campaigns", {
        method: "POST",
        body: payload
    });

    setCampaignId(result.id);

    window.history.replaceState(
        {},
        "",
        `/campaign-workspace.html?campaign_id=${result.id}`
    );

    const fullCampaign = await request(
        `/campaigns/${result.id}`
    );

    fillCampaign(fullCampaign);

    return fullCampaign;
}

async function generateCriteria() {

    generateButton.disabled = true;

    const originalButton = generateButton.innerHTML;

    generateButton.textContent =
        "Generating Job Criteria...";

    showMessage("AI is analyzing the job description...");

    try {

        if (!campaign) {
            campaign = await createCampaign();
        }

        const baseURL = (
            import.meta.env.VITE_API_BASE_URL || "/api"
        ).replace(/\/$/, "");

        const response = await fetch(
            `${baseURL}/campaigns/${campaign.id}/analyze-jd`,
            {
                method: "POST",
                signal: AbortSignal.timeout(90000)
            }
        );

        const result = await response.json();

        if (!response.ok) {

            throw new Error(
                typeof result.detail === "string"
                    ? result.detail
                    : JSON.stringify(result.detail ?? result)
            );
        }

        // Render the actual POST response directly.
        function findCriteria(data) {

            if (!data || typeof data !== "object") {
                return null;
            }

            if (Array.isArray(data)) {

                if (
                    data.length > 0 &&
                    data.every(item =>
                        item &&
                        typeof item.name === "string" &&
                        (
                            "category" in item ||
                            "is_required" in item
                        )
                    )
                ) {
                    return { criteria: data };
                }
            }

            if (
                Array.isArray(data.criteria) &&
                data.criteria.length > 0 &&
                data.criteria.every(item =>
                    item &&
                    typeof item.name === "string"
                )
            ) {
                return data;
            }

            for (const value of Object.values(data)) {

                const found = findCriteria(value);

                if (found) return found;
            }

            return null;
        }

        console.log("JD response:", result);

        const analysis = findCriteria(result);

        if (!analysis) {

            throw new Error(
                "No criteria found in API response. Response fields: " +
                Object.keys(result ?? {}).join(", ")
            );
        }

        criteria = analysis.criteria;

        renderCriteria(analysis);

        showMessage(
            `${criteria.length} criteria generated successfully.`
        );

    } catch (error) {

        showMessage(error.message, true);

    } finally {

        generateButton.disabled = isApproved();
        generateButton.innerHTML = originalButton;
    }
}

function renderCriteria(result = {}) {

    const heading = panel.firstElementChild;

    panel.replaceChildren(heading);

    if (result.role_summary) {

        const summary = document.createElement("p");

        summary.className =
            "text-sm text-on-surface-muted";

        summary.textContent = result.role_summary;

        panel.appendChild(summary);
    }

    renderGroup(
        "Required Criteria",
        criteria.filter(item => item.is_required)
    );

    renderGroup(
        "Preferred Criteria",
        criteria.filter(item => !item.is_required)
    );

    renderInformation(
        "JD Ambiguities",
        result.ambiguities
    );

    renderInformation(
        "Clarification Questions",
        result.clarification_questions
    );

    const approveButton = document.createElement("button");

    approveButton.id = "approve-criteria-live";

    approveButton.type = "button";

    approveButton.className =
        "w-full bg-primary text-on-primary rounded-lg p-3";

    approveButton.textContent = isApproved()
        ? "Criteria Approved"
        : "Approve Criteria";

    approveButton.disabled = isApproved();

    approveButton.addEventListener(
        "click",
        approveCriteria
    );

    panel.appendChild(approveButton);
}

function renderGroup(title, items) {

    if (!items.length) return;

    const section = document.createElement("section");

    section.className = "space-y-3";

    const heading = document.createElement("h3");

    heading.className = "font-semibold text-primary";
    heading.textContent = title;

    section.appendChild(heading);

    for (const criterion of items) {

        const card = document.createElement("div");

        card.className =
            "border border-outline rounded-lg bg-surface p-4";

        const name = document.createElement("p");

        name.className = "font-semibold";
        name.textContent = criterion.name;

        const category = document.createElement("p");

        category.className =
            "text-xs text-on-surface-muted mt-1";

        category.textContent =
            criterion.category || "Criterion";

        const evidence = document.createElement("p");

        evidence.className =
            "text-sm text-on-surface-muted mt-3";

        evidence.textContent =
            criterion.source_excerpt ||
            criterion.description ||
            "No source excerpt provided.";

        const weightLabel = document.createElement("label");

        weightLabel.className =
            "block text-sm font-medium mt-3";

        weightLabel.textContent = "Scoring Weight";

        const input = document.createElement("input");

        input.type = "number";
        input.min = "0.1";
        input.step = "0.1";
        input.required = true;

        input.value = criterion.weight ?? 1;

        input.disabled = isApproved();

        input.className =
            "w-full rounded border border-outline mt-2";

        input.addEventListener("input", () => {

            criterion.weight =
                input.value === ""
                    ? NaN
                    : input.valueAsNumber;
        });

        card.append(
            name,
            category,
            evidence,
            weightLabel,
            input
        );

        section.appendChild(card);
    }

    panel.appendChild(section);
}

function renderInformation(title, items) {

    if (!Array.isArray(items) || !items.length) return;

    const section = document.createElement("section");

    section.className =
        "border border-outline rounded-lg p-4";

    const heading = document.createElement("h3");

    heading.className = "font-semibold mb-3";
    heading.textContent = title;

    const list = document.createElement("ul");

    list.className =
        "list-disc pl-5 space-y-2 text-sm";

    for (const item of items) {

        const row = document.createElement("li");

        row.textContent = item;

        list.appendChild(row);
    }

    section.append(heading, list);
    panel.appendChild(section);
}

async function approveCriteria() {

    const button = $("approve-criteria-live");

    if (!criteria.length || !campaign) return;

    if (criteria.some(item =>
        !Number.isFinite(Number(item.weight)) ||
        Number(item.weight) <= 0
    )) {

        showMessage(
            "All scoring weights must be positive numbers.",
            true
        );

        return;
    }

    button.disabled = true;
    button.textContent = "Approving Criteria...";

    try {

        const payload = {

            criteria: criteria.map(item => ({

                name: item.name,
                category: item.category,
                description: item.description ?? null,
                is_required: Boolean(item.is_required),
                weight: Number(item.weight),
                source_excerpt: item.source_excerpt ?? null
            }))
        };

        await request(
            `/campaigns/${campaign.id}/criteria`,
            {
                method: "PUT",
                body: payload
            }
        );

        campaign = await request(
            `/campaigns/${campaign.id}`
        );

        setStatus(campaign.status);

        if (isApproved()) {

            showMessage(
                "Criteria approved successfully. Campaign READY."
            );

            button.textContent = "Criteria Approved";
            generateButton.disabled = true;

            panel.querySelectorAll("input")
                .forEach(input => input.disabled = true);

        } else {

            showMessage(
                `Criteria saved. Campaign status: ${campaign.status}`
            );

            button.textContent = "Approve Criteria";
        }

    } catch (error) {

        showMessage(error.message, true);

        button.textContent = "Approve Criteria";

    } finally {

        button.disabled = isApproved();
    }
}

async function initialize() {

    configureCreateButton();

    generateButton.removeAttribute("onclick");

    generateButton.addEventListener(
        "click",
        generateCriteria
    );

    renderEmpty("Loading campaign...");

    try {

        const newMode =
            new URLSearchParams(window.location.search)
                .get("new") === "1";

        let selectedCampaign;

        try {

            selectedCampaign =
                await initializeCampaignNavigation();

        } catch (error) {

            if (!newMode) throw error;
        }

        if (newMode || !selectedCampaign?.id) {

            resetForm();

            return;
        }

        const data = await request(
            `/campaigns/${selectedCampaign.id}`
        );

        fillCampaign(data);

        generateButton.disabled = isApproved();

        const saved = await request(
            `/campaigns/${campaign.id}/criteria`
        );

        criteria = Array.isArray(saved)
            ? saved
            : saved.criteria ?? [];

        if (criteria.length) {

            renderCriteria();

        } else {

            renderEmpty("Generate job criteria to begin.");
        }

    } catch (error) {

        renderEmpty("Unable to load saved criteria.");

        showMessage(error.message, true);
    }
}

initialize();
