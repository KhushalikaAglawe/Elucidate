import { simulatorAPI } from "../api/simulator.js";
import { initializeCampaignNavigation } from "../shared/navigation.js";

let campaign;
let baseline;

const money = value => value == null
    ? "Not configured"
    : "₹" + Number(value).toLocaleString("en-IN");

const main = document.querySelector("main");

async function initialize() {
    try {
        campaign = await initializeCampaignNavigation();

        if (!campaign?.id) {
            throw new Error("Select a campaign first.");
        }

        baseline = await simulatorAPI.getBaseline(campaign.id);

        renderSimulator();
        await loadHistory();

    } catch (error) {
        main.textContent = error.message;
    }
}

function renderSimulator() {

    main.innerHTML = `
        <div class="flex flex-col gap-gutter-lg">

            <section class="bg-surface-card border border-outline rounded-lg p-6">
                <h2 id="simulation-role"
                    class="text-xl font-semibold text-on-surface"></h2>

                <p class="text-on-surface-muted mt-2">
                    Explore how hiring constraints affect candidate feasibility.
                </p>
            </section>

            <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">

                <section class="bg-surface-card border border-outline rounded-lg p-6">

                    <h2 class="text-lg font-semibold mb-5">
                        Scenario Configuration
                    </h2>

                    <form id="simulation-form" class="space-y-5">

                        <div>
                            <label class="block mb-2">Scenario Name</label>

                            <input id="scenario-name"
                                class="w-full rounded border-outline"
                                value="Expanded Hiring Constraints"
                                required>
                        </div>

                        <div>
                            <label class="block mb-2">
                                Proposed Salary Budget (INR)
                            </label>

                            <input id="salary-budget"
                                type="number" min="0" step="1"
                                class="w-full rounded border-outline">

                            <p id="salary-display"
                                class="text-primary mt-2 font-semibold"></p>
                        </div>

                        <div>
                            <label class="block mb-2">
                                Maximum Notice Period (Days)
                            </label>

                            <input id="notice-period"
                                type="number" min="0" step="1"
                                class="w-full rounded border-outline">
                        </div>

                        <button id="run-simulation"
                            type="submit"
                            class="w-full bg-primary text-on-primary rounded-lg p-3">
                            Run What-If Simulation
                        </button>

                        <p id="simulation-message"
                            class="text-sm text-on-surface-muted"></p>
                    </form>

                </section>

                <section class="bg-surface-card border border-outline rounded-lg p-6">

                    <h2 class="text-lg font-semibold mb-5">
                        Candidate Pool Impact
                    </h2>

                    <div class="grid grid-cols-2 gap-4">

                        <div class="bg-surface rounded-lg p-5">
                            <p>Current Feasible</p>
                            <p id="before-count"
                               class="text-4xl mt-3 font-semibold">—</p>
                        </div>

                        <div class="bg-surface rounded-lg p-5">
                            <p>Revised Feasible</p>
                            <p id="after-count"
                               class="text-4xl mt-3 font-semibold text-primary">—</p>
                        </div>

                    </div>

                    <div class="bg-surface rounded-lg p-5 mt-4">
                        <p>Net Feasible Candidate Gain</p>
                        <p id="candidate-gain"
                           class="text-4xl mt-3 text-primary">—</p>
                    </div>

                    <div class="mt-5">
                        <p id="unknown-count"
                           class="text-on-surface-muted"></p>
                    </div>

                </section>

            </div>

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <h2 class="text-lg font-semibold mb-4">
                    Hiring Bottlenecks
                </h2>

                <div id="bottleneck-list"
                     class="grid grid-cols-1 md:grid-cols-2 gap-4"></div>

            </section>

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <h2 class="text-lg font-semibold mb-4">
                    Constraint Recommendations
                </h2>

                <div id="recommendation"
                     class="text-on-surface-muted">
                    Run a simulation to explore recommendations.
                </div>

                <div id="constraint-options"
                     class="space-y-3 mt-5"></div>

                <p class="mt-5 text-sm text-on-surface-muted">
                    Simulation results support human decisions.
                    They do not automatically shortlist or reject candidates.
                </p>

            </section>

            <section class="bg-surface-card border border-outline rounded-lg p-6">

                <h2 class="text-lg font-semibold mb-4">
                    Simulation History
                </h2>

                <div id="simulation-history"
                     class="space-y-3"></div>

            </section>

        </div>
    `;

    document.getElementById("simulation-role").textContent =
        campaign.job_title;

    const salary = document.getElementById("salary-budget");
    const notice = document.getElementById("notice-period");

    salary.value = baseline.salary_max_inr ?? "";
    notice.value = baseline.maximum_notice_days ?? "";

    document.getElementById("salary-display").textContent =
        money(baseline.salary_max_inr);

    document.getElementById("before-count").textContent =
        baseline.counts?.WITHIN_LIMITS ?? 0;

    document.getElementById("unknown-count").textContent =
        `Unknown feasibility: ${baseline.counts?.UNKNOWN ?? 0}`;

    salary.addEventListener("input", () => {
        document.getElementById("salary-display").textContent =
            money(salary.value === "" ? null : salary.value);
    });

    renderBottlenecks(baseline.bottlenecks);
    renderOptions(baseline.constraint_options);

    document.getElementById("simulation-form")
        .addEventListener("submit", runSimulation);
}


function renderBottlenecks(bottlenecks = {}) {

    const container = document.getElementById("bottleneck-list");

    container.replaceChildren();

    const entries = [
        ["Salary Budget", bottlenecks.SALARY_BUDGET ?? 0],
        ["Notice Period", bottlenecks.NOTICE_PERIOD ?? 0]
    ];

    for (const [label, count] of entries) {

        const card = document.createElement("div");

        card.className = "bg-surface rounded-lg p-5";

        const title = document.createElement("p");
        title.textContent = label;

        const number = document.createElement("p");
        number.className = "text-3xl font-semibold mt-2";
        number.textContent = count;

        card.append(title, number);
        container.appendChild(card);
    }
}


function renderOptions(options = []) {

    const container = document.getElementById("constraint-options");

    container.replaceChildren();

    for (const option of options ?? []) {

        const card = document.createElement("div");

        card.className =
            "border border-outline rounded-lg p-4";

        const salaryOption = option.constraint === "SALARY_BUDGET";

        const proposed = salaryOption
            ? money(option.proposed_value)
            : `${option.proposed_value} days`;

        card.textContent =
            `${option.constraint.replaceAll("_", " ")}: ` +
            `${proposed} — Potential feasible gain: ` +
            `${option.feasible_gain ?? 0}`;

        container.appendChild(card);
    }
}


async function runSimulation(event) {

    event.preventDefault();

    const button = document.getElementById("run-simulation");
    const message = document.getElementById("simulation-message");

    const salary = document.getElementById("salary-budget").value;
    const notice = document.getElementById("notice-period").value;

    button.disabled = true;
    button.textContent = "Running Simulation...";
    message.textContent = "";

    try {

        const result = await simulatorAPI.simulate(campaign.id, {

            scenario_name:
                document.getElementById("scenario-name").value,

            proposed_salary_max_inr:
                salary === "" ? null : Number(salary),

            proposed_notice_days:
                notice === "" ? null : Number(notice)
        });

        document.getElementById("before-count").textContent =
            result.baseline.counts.WITHIN_LIMITS;

        document.getElementById("after-count").textContent =
            result.revised.counts.WITHIN_LIMITS;

        const gain = result.feasible_gain ?? 0;

        document.getElementById("candidate-gain").textContent =
            gain > 0 ? `+${gain}` : gain;

        document.getElementById("unknown-count").textContent =
            `Unknown feasibility: ${result.revised.counts.UNKNOWN ?? 0}`;

        document.getElementById("recommendation").textContent =
            typeof result.recommendation === "string"
                ? result.recommendation
                : JSON.stringify(result.recommendation ?? "");

        renderBottlenecks(result.revised.bottlenecks);
        renderOptions(result.constraint_options);

        message.textContent = result.revised.total_candidates === 0
            ? "No candidates in this campaign. Upload resumes before comparing scenarios."
            : `Simulated ${money(result.revised.salary_max_inr)} / ${result.revised.maximum_notice_days ?? "Not configured"} days. ${result.revised.documented_and_feasible} candidates have required evidence and are within limits. Original campaign unchanged.`;

        await loadHistory();

    } catch (error) {

        message.textContent = error.message;

    } finally {

        button.disabled = false;
        button.textContent = "Run What-If Simulation";
    }
}


async function loadHistory() {

    const container = document.getElementById("simulation-history");

    try {

        const response = await simulatorAPI.getHistory(campaign.id);

        const history = Array.isArray(response)
            ? response
            : response.simulations ?? [];

        container.replaceChildren();

        if (!history.length) {
            container.textContent = "No saved simulations yet.";
            return;
        }

        for (const item of history) {

            const row = document.createElement("div");

            row.className =
                "border border-outline rounded-lg p-4";

            const title = document.createElement("h3");

            title.className = "font-semibold";
            title.textContent = item.scenario_name;

            const details = document.createElement("p");

            details.className = "text-on-surface-muted mt-2";

            details.textContent =
                `${money(item.proposed_salary_max_inr)} | ` +
                `${item.proposed_notice_days ?? "Unchanged"} days | ` +
                `Feasible: ${item.baseline_feasible_count ?? 0}` +
                ` → ${item.revised_feasible_count ?? 0}`;

            const meta = document.createElement("p");
        meta.className = "text-xs text-on-surface-muted mt-1";
        meta.textContent = item.results?.criteria_version ? "Criteria version " + item.results.criteria_version : "Criteria version not recorded";
        row.append(title, details, meta);
            container.appendChild(row);
        }

    } catch (error) {

        container.textContent = error.message;
    }
}

initialize();
