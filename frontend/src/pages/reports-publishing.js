import { reportsAPI } from "../api/reports.js";
import { initializeCampaignNavigation } from "../shared/navigation.js";

let campaign;
let brief;
let jobPost;

const main = document.querySelector("main");
const $ = id => document.getElementById(id);

async function initialize() {

    try {

        campaign = await initializeCampaignNavigation();

        if (!campaign?.id) {
            throw new Error("Select a campaign first.");
        }

        renderPage();

        await Promise.all([
            loadBrief(),
            loadPlatforms()
        ]);

    } catch (error) {
        main.textContent = error.message;
    }
}

function renderPage() {

    main.innerHTML = `
        <div class="flex flex-col gap-6">

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <h2 id="report-role"
                    class="text-xl font-semibold"></h2>

                <p class="text-on-surface-muted mt-2">
                    Turn hiring insights into actionable reports
                    and evidence-informed job postings.
                </p>

            </section>

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <div class="flex flex-wrap justify-between items-center gap-4 mb-5">

                    <h2 class="text-xl font-semibold">
                        Hiring Manager Alignment Brief
                    </h2>

                    <button id="download-report"
                        disabled
                        class="bg-primary text-on-primary rounded-lg px-5 py-3">
                        Download Brief
                    </button>

                </div>

                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">

                    <div class="bg-surface rounded-lg p-5">
                        <p>Total Candidates</p>
                        <p id="report-total"
                           class="text-3xl font-semibold mt-3">—</p>
                    </div>

                    <div class="bg-surface rounded-lg p-5">
                        <p>Analyzed Candidates</p>
                        <p id="report-analyzed"
                           class="text-3xl font-semibold mt-3">—</p>
                    </div>

                    <div class="bg-surface rounded-lg p-5">
                        <p>Documented & Feasible</p>
                        <p id="report-feasible"
                           class="text-3xl font-semibold mt-3 text-primary">—</p>
                    </div>

                </div>

                <h3 class="font-semibold mt-6 mb-3">
                    Executive Summary
                </h3>

                <p id="executive-summary"
                   class="text-on-surface-muted whitespace-pre-wrap">
                    Loading hiring insights...
                </p>

                <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">

                    <div>
                        <h3 class="font-semibold mb-3">Key Insights</h3>
                        <ul id="key-insights"
                            class="list-disc pl-5 space-y-2"></ul>
                    </div>

                    <div>
                        <h3 class="font-semibold mb-3">
                            Recommended Actions
                        </h3>
                        <ul id="recommended-actions"
                            class="list-disc pl-5 space-y-2"></ul>
                    </div>

                </div>

                <h3 class="font-semibold mt-6 mb-3">Limitations</h3>

                <ul id="report-limitations"
                    class="list-disc pl-5 space-y-2 text-on-surface-muted"></ul>

            </section>

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <h2 class="text-xl font-semibold mb-5">
                    AI Job Posting Generator
                </h2>

                <form id="job-post-form" class="space-y-5">

                    <div>
                        <label class="block mb-2">Company Name</label>

                        <input id="company-name"
                               class="w-full rounded border-outline"
                               placeholder="Enter company name">
                    </div>

                    <div>
                        <label class="block mb-2">
                            Application Instructions
                        </label>

                        <textarea id="application-instructions"
                            rows="3"
                            class="w-full rounded border-outline"
                            placeholder="How should candidates apply?"></textarea>
                    </div>

                    <button id="generate-post"
                            type="submit"
                            class="bg-primary text-on-primary rounded-lg px-6 py-3">
                        Generate Job Posting
                    </button>

                    <button id="load-saved-post"
                            type="button"
                            class="border border-outline rounded-lg px-6 py-3">
                        Load Saved Draft
                    </button>

                    <p id="post-message"
                       class="text-sm text-on-surface-muted"></p>

                </form>

                <div class="mt-6">

                    <label class="block font-semibold mb-3">
                        Review Job Posting
                    </label>

                    <textarea id="job-post-preview"
                              rows="16"
                              class="w-full rounded-lg border-outline"
                              placeholder="Generated job posting will appear here"></textarea>

                </div>

                <div class="flex flex-wrap gap-3 mt-4">

                    <button id="copy-job-post"
                            class="bg-primary text-on-primary rounded-lg px-5 py-3">
                        Copy Job Posting
                    </button>

                    <button id="download-job-post"
                            class="border border-outline rounded-lg px-5 py-3">
                        Download Job Posting
                    </button>

                </div>

                <p class="text-sm text-on-surface-muted mt-4">
                    Human review is required before publication.
                    Elucidate does not automatically publish job advertisements.
                </p>

                <h3 class="font-semibold mt-6 mb-3">
                    JD Refinement Suggestions
                </h3>

                <ul id="jd-refinements"
                    class="list-disc pl-5 space-y-2"></ul>

                <h3 class="font-semibold mt-6 mb-3">
                    Validation Warnings
                </h3>

                <ul id="validation-warnings"
                    class="list-disc pl-5 space-y-2"></ul>

            </section>

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <h2 class="text-xl font-semibold mb-5">
                    Recommended Job Platforms
                </h2>

                <div id="platform-list"
                     class="grid grid-cols-1 md:grid-cols-2 gap-5"></div>

                <p id="platform-note"
                   class="text-sm text-on-surface-muted mt-4"></p>

            </section>
        </div>
    `;

    $("report-role").textContent = campaign.job_title;

    $("job-post-form")
        .addEventListener("submit", generateJobPost);

    $("download-report")
        .addEventListener("click", downloadBrief);

    $("copy-job-post")
        .addEventListener("click", copyJobPost);

    $("download-job-post")
        .addEventListener("click", downloadJobPost);

    $("load-saved-post")
        .addEventListener("click", loadSavedPost);
}

function asText(value) {
    if (value == null) return "";
    return typeof value === "string"
        ? value
        : JSON.stringify(value);
}

function renderList(id, items) {

    const container = $(id);
    container.replaceChildren();

    const values = Array.isArray(items)
        ? items
        : items ? [items] : [];

    if (!values.length) {
        const item = document.createElement("li");
        item.textContent = "No items recorded.";
        container.appendChild(item);
        return;
    }

    for (const value of values) {

        const item = document.createElement("li");
        item.textContent = asText(value);

        container.appendChild(item);
    }
}

async function loadBrief() {

    try {

        brief = await reportsAPI.getBrief(campaign.id);

        $("report-total").textContent =
            brief.total_candidates ?? "—";

        $("report-analyzed").textContent =
            brief.analyzed_candidates ?? "—";

        $("report-feasible").textContent =
            brief.documented_and_feasible ?? "—";

        $("executive-summary").textContent =
            asText(brief.executive_summary);

        renderList("key-insights", brief.key_insights);

        renderList("recommended-actions",
            brief.recommended_actions);

        renderList("report-limitations",
            brief.limitations);

        $("download-report").disabled = false;

    } catch (error) {

        $("executive-summary").textContent =
            error.message;
    }
}

async function generateJobPost(event) {

    event.preventDefault();

    const instructions =
        $("application-instructions").value.trim();

    const words = instructions
        .split(" ")
        .filter(Boolean);

    const hasLink =
        instructions.includes("https://") ||
        instructions.includes("http://");

    const hasEmail =
        instructions.includes("@") &&
        instructions.includes(".");

    if (
        instructions &&
        !hasLink &&
        !hasEmail &&
        (instructions.length < 15 || words.length < 3)
    ) {
        $("post-message").textContent =
            "Please provide meaningful application instructions, an email address, or an application URL.";
        return;
    }

    const button = $("generate-post");

    button.disabled = true;
    button.textContent = "Generating Job Posting...";

    $("post-message").textContent =
        "Analyzing job requirements...";

    try {

        jobPost = await reportsAPI.generateJobPost(
            campaign.id,
            {
                company_name:
                    $("company-name").value.trim() || null,

                application_instructions:
                    $("application-instructions").value.trim() || null
            }
        );

        renderJobPost(jobPost);

        $("post-message").textContent =
            "Job posting generated. Review before publication.";

    } catch (error) {

        $("post-message").textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Generate Job Posting";
    }
}

async function loadSavedPost() {

    $("post-message").textContent = "Loading saved draft...";

    try {

        jobPost = await reportsAPI.getJobPost(campaign.id);

        if (jobPost.criteria_version_stale) {
            $("job-post-preview").value = "";
            $("post-message").textContent = "Draft belongs to earlier criteria. Generate again before copying or downloading.";
            return;
        }
        renderJobPost(jobPost);

        $("post-message").textContent =
            jobPost.criteria_version_stale
                ? "Draft is outdated. Generate again."
                : "Saved draft loaded.";

    } catch (error) {

        $("post-message").textContent = error.message;
    }
}

function renderJobPost(post) {

    $("job-post-preview").value =
        asText(post.job_post_text);

    renderList("jd-refinements",
        post.jd_refinement_suggestions);

    renderList("validation-warnings",
        post.validation_warnings);
}

async function loadPlatforms() {

    const container = $("platform-list");

    try {

        const response = await reportsAPI.getPlatforms(
            campaign.id
        );

        container.replaceChildren();

        for (const platform of response.platforms ?? []) {

            const card = document.createElement("div");

            card.className =
                "border border-outline rounded-lg p-5";

            const title = document.createElement("h3");

            title.className = "text-lg font-semibold";
            title.textContent = platform.platform;

            const reason = document.createElement("p");

            reason.className = "text-on-surface-muted mt-3";
            reason.textContent = asText(platform.reason);

            const strategy = document.createElement("p");

            strategy.className = "mt-3";
            strategy.textContent = asText(platform.strategy);

            card.append(title, reason, strategy);

            if (platform.url) {

                try {

                    const url = new URL(platform.url);

                    if (["https:", "http:"].includes(url.protocol)) {

                        const link = document.createElement("a");

                        link.href = url.href;
                        link.target = "_blank";
                        link.rel = "noopener noreferrer";

                        link.className =
                            "inline-block mt-4 text-primary font-semibold underline";

                        link.textContent = "Visit Platform";

                        card.appendChild(link);
                    }

                } catch {}
            }

            container.appendChild(card);
        }

        if (!container.children.length) {
            container.textContent = "No recommendations available.";
        }

        $("platform-note").textContent =
            asText(response.note);

    } catch (error) {

        container.textContent = error.message;
    }
}

function downloadText(filename, content) {

    const blob = new Blob(
        [content],
        { type: "text/plain;charset=utf-8" }
    );

    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = filename;

    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function downloadBrief() {

    if (!brief) return;

    const content = [
        "ELUCIDATE — HIRING MANAGER ALIGNMENT BRIEF",
        "",
        `Role: ${campaign.job_title}`,
        `Total candidates: ${brief.total_candidates ?? "Unknown"}`,
        `Analyzed candidates: ${brief.analyzed_candidates ?? "Unknown"}`,
        `Documented and feasible: ${brief.documented_and_feasible ?? "Unknown"}`,
        "",
        "EXECUTIVE SUMMARY",
        asText(brief.executive_summary),
        "",
        "KEY INSIGHTS",
        asText(brief.key_insights),
        "",
        "RECOMMENDED ACTIONS",
        asText(brief.recommended_actions),
        "",
        "HIRING BOTTLENECKS",
        asText(brief.bottlenecks),
        "",
        "LIMITATIONS",
        asText(brief.limitations)
    ].join("\n");

    downloadText(
        "Elucidate_Hiring_Manager_Brief.txt",
        content
    );
}

async function copyJobPost() {

    const content = $("job-post-preview").value.trim();

    if (!content) {
        $("post-message").textContent =
            "Generate a job posting first.";
        return;
    }

    try {

        await navigator.clipboard.writeText(content);

        $("post-message").textContent =
            "Job posting copied successfully.";

    } catch {

        $("job-post-preview").select();

        $("post-message").textContent =
            "Press Command+C to copy.";
    }
}

function downloadJobPost() {

    const content = $("job-post-preview").value.trim();

    if (!content) {
        $("post-message").textContent =
            "Generate a job posting first.";
        return;
    }

    downloadText(
        "Elucidate_Job_Posting.txt",
        content
    );
}

initialize();
