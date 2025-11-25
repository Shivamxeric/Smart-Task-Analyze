// const API_BASE = "http://localhost:8000/api/tasks";
const API_BASE = "http://127.0.0.1:8000/api/tasks";

let tasks = [];

const taskForm = document.getElementById("task-form");
const taskListEl = document.getElementById("task-list");
const jsonInput = document.getElementById("json-input");
const loadJsonBtn = document.getElementById("load-json-btn");
const strategySelect = document.getElementById("strategy");
const analyzeBtn = document.getElementById("analyze-btn");
const suggestBtn = document.getElementById("suggest-btn");
const loadingEl = document.getElementById("loading");
const errorEl = document.getElementById("error");
const resultTable = document.getElementById("result-table");
const resultBody = document.getElementById("result-body");

function refreshTaskList() {
  taskListEl.textContent = JSON.stringify(tasks, null, 2);
}

taskForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const title = document.getElementById("title").value.trim();
  const id = document.getElementById("id").value.trim();
  const due_date = document.getElementById("due_date").value || null;
  const estimated_hoursVal = document.getElementById("estimated_hours").value;
  const estimated_hours = estimated_hoursVal ? parseFloat(estimated_hoursVal) : null;
  const importance = parseInt(document.getElementById("importance").value, 10);
  const depsText = document.getElementById("dependencies").value.trim();

  if (!title || !importance) {
    alert("Title and Importance are required.");
    return;
  }

  const dependencies = depsText
    ? depsText.split(",").map((d) => d.trim()).filter(Boolean)
    : [];

  const task = {
    title,
    importance,
    dependencies,
  };

  if (id) task.id = id;
  if (due_date) task.due_date = due_date;
  if (estimated_hours !== null) task.estimated_hours = estimated_hours;

  tasks.push(task);
  refreshTaskList();
  taskForm.reset();
});

loadJsonBtn.addEventListener("click", () => {
  if (!jsonInput.value.trim()) return;
  try {
    const parsed = JSON.parse(jsonInput.value);
    if (!Array.isArray(parsed)) {
      alert("JSON must be an array of tasks.");
      return;
    }
    tasks = parsed;
    refreshTaskList();
  } catch (err) {
    alert("Invalid JSON.");
  }
});

function showLoading(isLoading) {
  loadingEl.classList.toggle("hidden", !isLoading);
}

function showError(message) {
  if (!message) {
    errorEl.classList.add("hidden");
    errorEl.textContent = "";
  } else {
    errorEl.classList.remove("hidden");
    errorEl.textContent = message;
  }
}

function renderResults(resultTasks) {
  resultBody.innerHTML = "";
  if (!resultTasks || resultTasks.length === 0) {
    resultTable.classList.add("hidden");
    return;
  }
  resultTasks.forEach((t) => {
    const tr = document.createElement("tr");
    if (t.priority_label === "High") tr.classList.add("high-priority");
    if (t.priority_label === "Medium") tr.classList.add("medium-priority");
    if (t.priority_label === "Low") tr.classList.add("low-priority");

    const cells = [
      t.title,
      t.due_date || "",
      t.estimated_hours ?? "",
      t.importance,
      t.score,
      t.priority_label,
      t.explanation,
    ];
    cells.forEach((val) => {
      const td = document.createElement("td");
      td.textContent = val;
      tr.appendChild(td);
    });

    resultBody.appendChild(tr);
  });
  resultTable.classList.remove("hidden");
}

analyzeBtn.addEventListener("click", async () => {
  if (tasks.length === 0) {
    alert("Add at least one task.");
    return;
  }
  showError("");
  showLoading(true);

  try {
    const resp = await fetch(`${API_BASE}/analyze/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tasks,
        strategy: strategySelect.value,
      }),
    });
    const data = await resp.json();
    if (!resp.ok) {
      showError(data.detail || "Error analyzing tasks.");
      renderResults([]);
    } else {
      renderResults(data.tasks);
    }
  } catch (err) {
    showError("Network error. Is backend running?");
  } finally {
    showLoading(false);
  }
});

suggestBtn.addEventListener("click", async () => {
  if (tasks.length === 0) {
    alert("Add at least one task.");
    return;
  }
  showError("");
  showLoading(true);

  try {
    const tasksParam = encodeURIComponent(JSON.stringify(tasks));
    const strategy = encodeURIComponent(strategySelect.value);
    const url = `${API_BASE}/suggest/?strategy=${strategy}&tasks=${tasksParam}`;

    const resp = await fetch(url);
    const data = await resp.json();
    if (!resp.ok) {
      showError(data.detail || "Error fetching suggestions.");
      renderResults([]);
    } else {
      renderResults(data.tasks);
    }
  } catch (err) {
    showError("Network error while fetching suggestions.");
  } finally {
    showLoading(false);
  }
});

refreshTaskList();
