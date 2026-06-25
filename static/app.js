const THEME_STORAGE_KEY = "ai-research-decision-theme";

const stepTargets = {
  Researcher: { result: "researcherResult", time: "researcherTime" },
  Analyst: { result: "analystResult", time: "analystTime" },
  Skeptic: { result: "skepticResult", time: "skepticTime" },
  "Decision Agent": { result: "decisionResult", time: "decisionTime" },
};

const progressLabels = [
  "Researcher: framing the decision",
  "Analyst: evaluating upside and risk",
  "Skeptic: stress-testing assumptions",
  "Decision Agent: synthesizing recommendation",
];

let form;
let submitButton;
let statusText;
let progressList;
let errorBox;
let recentRuns;
let refreshRunsButton;
let themeToggle;
let themeToggleLabel;
let progressTimer = null;

function bindElements() {
  form = document.getElementById("analysisForm");
  submitButton = document.getElementById("submitButton");
  statusText = document.getElementById("statusText");
  progressList = document.getElementById("progressList");
  errorBox = document.getElementById("errorBox");
  recentRuns = document.getElementById("recentRuns");
  refreshRunsButton = document.getElementById("refreshRunsButton");
  themeToggle = document.getElementById("themeToggle");
  themeToggleLabel = document.getElementById("themeToggleLabel");
}

function ensureElement(element, id) {
  if (!element) {
    throw new Error(`Missing required page element: #${id}`);
  }
}

function getPreferredTheme() {
  const saved = window.localStorage.getItem(THEME_STORAGE_KEY);
  if (saved === "light" || saved === "dark") {
    return saved;
  }

  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function applyTheme(theme) {
  document.documentElement.setAttribute("data-theme", theme);
  if (!themeToggle || !themeToggleLabel) {
    return;
  }

  const nextTheme = theme === "dark" ? "light" : "dark";
  themeToggle.setAttribute("aria-pressed", String(theme === "dark"));
  themeToggle.setAttribute("aria-label", `Switch to ${nextTheme} mode`);
  themeToggle.setAttribute("data-theme", theme);
  themeToggleLabel.textContent = theme === "dark" ? "Dark mode" : "Light mode";
}

function initializeTheme() {
  const initialTheme = getPreferredTheme();
  applyTheme(initialTheme);

  if (!themeToggle) {
    return;
  }

  themeToggle.addEventListener("click", () => {
    const current = document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
    const next = current === "dark" ? "light" : "dark";
    window.localStorage.setItem(THEME_STORAGE_KEY, next);
    applyTheme(next);
  });
}

function escapeHtml(value) {
  return String(value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function renderList(title, items) {
  const lines = items.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  return `<h4>${escapeHtml(title)}</h4><ul>${lines}</ul>`;
}

function getVerdictClass(verdict) {
  const normalized = String(verdict || "").toLowerCase();
  if (normalized.includes("yes") || normalized.includes("go") || normalized.includes("proceed")) {
    return "run-verdict-positive";
  }
  if (normalized.includes("no") || normalized.includes("stop") || normalized.includes("reject")) {
    return "run-verdict-negative";
  }
  return "run-verdict-caution";
}

function setMetrics(metrics = { word_count: 0, agent_count: 4, estimated_time_saved_minutes: 0 }) {
  document.getElementById("wordCountMetric").textContent = metrics.word_count ?? 0;
  document.getElementById("agentCountMetric").textContent = metrics.agent_count ?? 4;
  document.getElementById("timeSavedMetric").textContent = `${metrics.estimated_time_saved_minutes ?? 0}m`;
}

function resetResults() {
  Object.values(stepTargets).forEach((target) => {
    document.getElementById(target.time).textContent = "Pending";
  });
}

function renderResearcher(data) {
  return `
    <p>${escapeHtml(data.clarified_problem)}</p>
    ${renderList("Assumptions", data.assumptions)}
    ${renderList("Evaluation Criteria", data.evaluation_criteria)}
    ${renderList("Research Framing", data.research_framing)}
  `;
}

function renderAnalyst(data) {
  return `
    ${renderList("Market Attractiveness", data.market_attractiveness)}
    ${renderList("Feasibility", data.feasibility)}
    ${renderList("User Pain Points", data.user_pain_points)}
    ${renderList("Risks", data.risks)}
    <h4>Opportunity Summary</h4>
    <p>${escapeHtml(data.opportunity_summary)}</p>
  `;
}

function renderSkeptic(data) {
  return `
    ${renderList("Strongest Objections", data.strongest_objections)}
    ${renderList("Weak Assumptions", data.weak_assumptions)}
    ${renderList("Missing Evidence", data.missing_evidence)}
    ${renderList("Failure Modes", data.failure_modes)}
  `;
}

function renderDecision(data) {
  return `
    <div class="decision-badge">${escapeHtml(data.verdict)} • Confidence ${escapeHtml(data.confidence_score)}/10</div>
    ${renderList("Rationale", data.rationale)}
    ${renderList("Top 3 Next Actions", data.top_next_actions)}
    ${renderList("Evidence That Could Change The Decision", data.decision_changing_evidence)}
  `;
}

function renderProgressItems(activeIndex = -1) {
  if (!progressList) {
    return;
  }

  progressList.innerHTML = progressLabels
    .map((label, index) => {
      const state = index < activeIndex ? "Done" : index === activeIndex ? "Running" : "Queued";
      const classes = ["progress-item"];
      if (index === activeIndex) classes.push("active");
      if (index < activeIndex) classes.push("done");

      return `
        <div class="${classes.join(" ")}">
          <span class="progress-label">${label}</span>
          <span class="progress-state">${state}</span>
        </div>
      `;
    })
    .join("");
}

function startProgressSimulation() {
  let index = 0;
  renderProgressItems(index);
  progressTimer = window.setInterval(() => {
    index = Math.min(index + 1, progressLabels.length - 1);
    renderProgressItems(index);
  }, 1400);
}

function stopProgressSimulation() {
  if (progressTimer) {
    window.clearInterval(progressTimer);
    progressTimer = null;
  }
}

function formatTimestamp(value) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Completed" : date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
}

function updateStepTimes(steps) {
  steps.forEach((step) => {
    const target = stepTargets[step.agent];
    if (!target) return;
    document.getElementById(target.time).textContent = `${formatTimestamp(step.completed_at)} • ${step.duration_ms} ms`;
  });
}

function showError(message) {
  if (!errorBox) {
    console.error(message);
    return;
  }

  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

function clearError() {
  if (!errorBox) {
    return;
  }

  errorBox.textContent = "";
  errorBox.classList.add("hidden");
}

async function loadRecentRuns() {
  if (!recentRuns) {
    return;
  }

  try {
    const response = await fetch("/api/runs/recent");
    if (!response.ok) {
      recentRuns.innerHTML = "Unable to load runs.";
      recentRuns.classList.add("empty-state");
      return;
    }

    const runs = await response.json();
    if (!runs.length) {
      recentRuns.innerHTML = "No runs yet.";
      recentRuns.classList.add("empty-state");
      return;
    }

    recentRuns.classList.remove("empty-state");
    recentRuns.innerHTML = runs
      .map(
        (run) => `
          <div class="run-item">
            <p>${escapeHtml(run.question)}</p>
            <div class="run-meta">
              <span class="run-verdict ${getVerdictClass(run.decision_verdict)}">${escapeHtml(run.decision_verdict)}</span>
              <span class="run-time">${formatTimestamp(run.created_at)}</span>
            </div>
          </div>
        `
      )
      .join("");
  } catch (error) {
    recentRuns.innerHTML = "Unable to load runs.";
    recentRuns.classList.add("empty-state");
    console.error(error);
  }
}

async function handleSubmit(event) {
  event.preventDefault();
  clearError();
  resetResults();
  setMetrics();

  const payload = {
    question: document.getElementById("question").value.trim(),
    context: document.getElementById("context").value.trim(),
    decision_goal: document.getElementById("decisionGoal").value.trim(),
  };

  if (!payload.question) {
    showError("Enter a business question before running the engine.");
    return;
  }

  submitButton.disabled = true;
  statusText.textContent = "Running four-agent workflow...";
  startProgressSimulation();

  try {
    const response = await fetch("/api/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const body = await response.json();
    if (!response.ok) {
      throw new Error(body.detail || "Request failed.");
    }

    stopProgressSimulation();
    renderProgressItems(progressLabels.length);
    statusText.textContent = `Complete in ${body.metrics.total_runtime_ms} ms`;

    document.getElementById("researcherResult").innerHTML = renderResearcher(body.researcher);
    document.getElementById("analystResult").innerHTML = renderAnalyst(body.analyst);
    document.getElementById("skepticResult").innerHTML = renderSkeptic(body.skeptic);
    document.getElementById("decisionResult").innerHTML = renderDecision(body.decision);

    updateStepTimes(body.steps);
    setMetrics(body.metrics);
    await loadRecentRuns();
  } catch (error) {
    stopProgressSimulation();
    renderProgressItems(-1);
    statusText.textContent = "Run failed. Review the error and retry.";
    showError(error.message);
  } finally {
    submitButton.disabled = false;
  }
}

function bootApp() {
  bindElements();

  ensureElement(form, "analysisForm");
  ensureElement(submitButton, "submitButton");
  ensureElement(statusText, "statusText");
  ensureElement(progressList, "progressList");
  ensureElement(errorBox, "errorBox");
  ensureElement(recentRuns, "recentRuns");
  ensureElement(refreshRunsButton, "refreshRunsButton");

  form.addEventListener("submit", handleSubmit);
  refreshRunsButton.addEventListener("click", loadRecentRuns);

  initializeTheme();
  renderProgressItems(-1);
  loadRecentRuns();
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", () => {
    try {
      bootApp();
    } catch (error) {
      console.error(error);
      showError(error.message || "The page failed to initialize.");
    }
  });
} else {
  try {
    bootApp();
  } catch (error) {
    console.error(error);
    showError(error.message || "The page failed to initialize.");
  }
}
