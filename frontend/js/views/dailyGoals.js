import { api } from "../api.js";
import {
  CATEGORIES,
  MOODS,
  PRIORITIES,
  closeModal,
  confirmDialog,
  escapeHtml,
  formatDateTimeIst,
  formatDurationMinutes,
  formatReadableDate,
  openModal,
  optionsHtml,
  priorityBadge,
  showToast,
  statusBadge,
  todayIstIso,
} from "../utils.js";

function shiftDate(dateStr, deltaDays) {
  const [y, m, d] = dateStr.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d + deltaDays));
  const iso = dt.toISOString().slice(0, 10);
  if (iso < "2027-01-01") return "2027-01-01";
  if (iso > "2027-12-31") return "2027-12-31";
  return iso;
}

export function openTaskFormModal({ planDate, task = null, onSaved }) {
  const isEdit = Boolean(task);
  openModal(
    isEdit ? "Edit Task" : `Add Task · ${planDate}`,
    `
      <form id="taskForm">
        <div class="form-group">
          <label class="form-label">Task Title *</label>
          <input class="form-control" name="title" required maxlength="220" placeholder="e.g. Complete Python OOP inheritance exercise" value="${escapeHtml(task?.title || "")}" />
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Category</label>
            <select class="form-control" name="category">${optionsHtml(CATEGORIES, task?.category || "Python")}</select>
          </div>
          <div class="form-group">
            <label class="form-label">Priority</label>
            <select class="form-control" name="priority">${optionsHtml(PRIORITIES, task?.priority || "High")}</select>
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Estimated Minutes</label>
            <input type="number" class="form-control" name="estimated_minutes" min="0" max="1440" value="${task?.estimated_minutes ?? 60}" />
          </div>
          <div class="form-group">
            <label class="form-label">Actual Study Minutes</label>
            <input type="number" class="form-control" name="actual_minutes" min="0" max="1440" value="${task?.actual_minutes ?? 0}" />
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Task Notes / Description</label>
          <textarea class="form-control" name="notes" placeholder="Optional notes, problem links, or takeaways...">${escapeHtml(task?.notes || "")}</textarea>
        </div>
        <div class="form-group">
          <label class="form-check">
            <input type="checkbox" name="is_required" ${(task ? task.is_required : true) ? "checked" : ""} />
            <span><strong>Required for Daily Attendance</strong> (uncheck for optional/bonus tasks)</span>
          </label>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="taskCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">${isEdit ? "Save Changes" : "Add Task"}</button>
        </div>
      </form>
    `,
    {
      onMount: (body) => {
        body.querySelector("#taskCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#taskForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          const payload = {
            title: String(fd.get("title") || "").trim(),
            category: String(fd.get("category")),
            priority: String(fd.get("priority")),
            estimated_minutes: Number(fd.get("estimated_minutes") || 0),
            actual_minutes: Number(fd.get("actual_minutes") || 0),
            notes: String(fd.get("notes") || "").trim() || null,
            is_required: e.target.is_required.checked,
          };
          if (!payload.title) {
            showToast("Task title is required.", "error");
            return;
          }
          try {
            if (isEdit) {
              await api.updateTask(task.id, payload);
              showToast("Task updated.");
            } else {
              await api.createTask({ ...payload, plan_date: planDate });
              showToast("Task added to daily plan.");
            }
            closeModal();
            if (typeof onSaved === "function") onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}

export async function renderDailyGoals(container, ctx) {
  const selectedDate = ctx.params?.date || ctx.state.selectedDate || todayIstIso();
  ctx.state.selectedDate = selectedDate;

  const plan = await api.dailyPlan(selectedDate);
  const tasks = plan.tasks || [];
  const att = plan.attendance || { status: "PENDING", required_completed: 0, required_total: 0, completion_percentage: 0 };

  container.innerHTML = `
    <div class="view-enter">
      <!-- Date Switcher Toolbar -->
      <div class="card card-compact mb-16">
        <div class="flex flex-wrap items-center justify-between gap-12">
          <div class="flex items-center gap-8">
            <button class="btn btn-secondary btn-sm" id="prevDayBtn">← Prev</button>
            <input type="date" id="dailyDatePicker" class="form-control mono" style="width:auto;" min="2027-01-01" max="2027-12-31" value="${selectedDate}" />
            <button class="btn btn-secondary btn-sm" id="nextDayBtn">Next →</button>
            <button class="btn btn-ghost btn-sm" id="todayBtn">Today</button>
          </div>
          <div class="flex flex-wrap items-center gap-8">
            <span class="badge badge-category">Day ${plan.day_number} / 365</span>
            ${plan.week_number ? `<span class="badge badge-slate">Week ${plan.week_number}</span>` : ""}
            ${statusBadge(att.status)}
            <button class="btn btn-primary btn-sm" id="addDailyTaskBtn">+ Add Task</button>
          </div>
        </div>
      </div>

      <!-- Summary Row -->
      <div class="grid grid-4 mb-16">
        <div class="stat-card">
          <div class="stat-label">Date</div>
          <div style="font-size:17px;font-weight:800;margin-top:4px;">${escapeHtml(formatReadableDate(selectedDate))}</div>
          <div class="stat-foot">${escapeHtml(plan.phase_title || "2027 Roadmap")}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Attendance Status</div>
          <div class="mt-12">${statusBadge(att.status)}</div>
          <div class="stat-foot">Required: ${att.required_completed} / ${att.required_total}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Completion</div>
          <div class="stat-value">${plan.progress_percentage}%</div>
          <div class="progress-bar-wrap thin"><div class="progress-bar-fill" style="width:${plan.progress_percentage}%"></div></div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Study Logged</div>
          <div class="stat-value">${plan.study_hours_logged}<span style="font-size:14px;color:var(--text-muted);"> hrs</span></div>
          <div class="stat-foot">Target goal: ${plan.target_hours}h</div>
        </div>
      </div>

      <div class="grid grid-asymmetric">
        <!-- Tasks Column -->
        <div class="card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Tasks (${plan.completed_tasks_count}/${plan.total_tasks_count})</h3>
              <p class="card-subtitle">Required tasks govern attendance automatically. Optional tasks add bonus mastery.</p>
            </div>
            <select id="dailyCatFilter" class="form-control" style="width:160px;">
              <option value="">All Categories</option>
              ${optionsHtml(CATEGORIES, "")}
            </select>
          </div>
          <div class="task-list" id="dailyTaskList">
            ${renderTaskItems(tasks)}
          </div>
        </div>

        <!-- Objective, Notes & Reflection -->
        <div class="flex flex-col gap-16">
          <form id="dailyMetaForm" class="card">
            <div class="card-header">
              <h3 class="card-title">Daily Objective & Journal</h3>
              <button type="submit" class="btn btn-primary btn-sm">Save Plan</button>
            </div>
            <div class="form-group">
              <label class="form-label">Main Daily Objective</label>
              <input class="form-control" name="main_objective" maxlength="255" placeholder="What is the single most important win today?" value="${escapeHtml(plan.main_objective || "")}" />
            </div>
            <div class="form-row">
              <div class="form-group">
                <label class="form-label">Mood / Energy</label>
                <select class="form-control" name="mood">
                  <option value="">Select mood...</option>
                  ${optionsHtml(MOODS, plan.mood || "")}
                </select>
              </div>
              <div class="form-group">
                <label class="form-label">Study Goal (hrs)</label>
                <input type="number" step="0.5" min="0.5" max="16" class="form-control" name="target_hours" value="${plan.target_hours ?? 6}" />
              </div>
            </div>
            <div class="form-group">
              <label class="form-label">Personal Notes</label>
              <textarea class="form-control" name="notes" placeholder="Links, code snippets, questions to research...">${escapeHtml(plan.notes || "")}</textarea>
            </div>
            <div class="form-group" style="margin-bottom:0;">
              <label class="form-label">End-of-Day Reflection</label>
              <textarea class="form-control" name="reflection" placeholder="What went well? What slowed you down? What will you improve tomorrow?">${escapeHtml(plan.reflection || "")}</textarea>
            </div>
          </form>
        </div>
      </div>
    </div>
  `;

  function renderTaskItems(list) {
    if (!list.length) {
      return `<div class="empty-state" style="padding:32px;"><p>No tasks match this view. Click "+ Add Task" to plan your day.</p></div>`;
    }
    return list
      .map(
        (t) => `
      <div class="task-item ${t.is_completed ? "completed" : ""}">
        <button class="task-checkbox ${t.is_completed ? "checked" : ""}" data-toggle="${t.id}" title="Toggle completion">
          ${t.is_completed ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5L20 7"/></svg>` : ""}
        </button>
        <div class="task-content">
          <div class="task-title">${escapeHtml(t.title)}</div>
          ${t.notes ? `<div style="font-size:12px;color:var(--text-secondary);margin-top:3px;">${escapeHtml(t.notes)}</div>` : ""}
          <div class="task-meta">
            <span class="badge badge-category">${escapeHtml(t.category)}</span>
            ${priorityBadge(t.priority)}
            <span class="badge ${t.is_required ? "badge-emerald" : "badge-slate"}">${t.is_required ? "Required" : "Optional"}</span>
            <span class="mono">Est: ${formatDurationMinutes(t.estimated_minutes)}</span>
            ${t.actual_minutes ? `<span class="mono">Actual: ${formatDurationMinutes(t.actual_minutes)}</span>` : ""}
            ${t.completed_at ? `<span>Done: ${escapeHtml(formatDateTimeIst(t.completed_at))}</span>` : ""}
          </div>
        </div>
        <div class="task-actions">
          <button class="icon-btn" data-edit="${t.id}" title="Edit task">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
          </button>
          <button class="icon-btn danger" data-delete="${t.id}" title="Delete task">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6M14 11v6"/></svg>
          </button>
        </div>
      </div>`
      )
      .join("");
  }

  function wireTaskEvents() {
    container.querySelectorAll("[data-toggle]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        try {
          await api.toggleTask(btn.getAttribute("data-toggle"));
          showToast("Task status & attendance updated.");
          ctx.reload();
        } catch (err) {
          showToast(err.message, "error");
        }
      });
    });
    container.querySelectorAll("[data-edit]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = Number(btn.getAttribute("data-edit"));
        const task = tasks.find((t) => t.id === id);
        if (task) openTaskFormModal({ planDate: selectedDate, task, onSaved: () => ctx.reload() });
      });
    });
    container.querySelectorAll("[data-delete]").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const id = Number(btn.getAttribute("data-delete"));
        const ok = await confirmDialog("Delete Task", "Remove this task from your daily plan? Attendance will recalculate automatically.");
        if (!ok) return;
        try {
          await api.deleteTask(id);
          showToast("Task deleted.");
          ctx.reload();
        } catch (err) {
          showToast(err.message, "error");
        }
      });
    });
  }

  wireTaskEvents();

  container.querySelector("#dailyCatFilter")?.addEventListener("change", (e) => {
    const cat = e.target.value;
    const filtered = cat ? tasks.filter((t) => t.category === cat) : tasks;
    container.querySelector("#dailyTaskList").innerHTML = renderTaskItems(filtered);
    wireTaskEvents();
  });

  container.querySelector("#dailyDatePicker")?.addEventListener("change", (e) => {
    if (e.target.value) ctx.navigate("daily-goals", { date: e.target.value });
  });
  container.querySelector("#prevDayBtn")?.addEventListener("click", () => {
    ctx.navigate("daily-goals", { date: shiftDate(selectedDate, -1) });
  });
  container.querySelector("#nextDayBtn")?.addEventListener("click", () => {
    ctx.navigate("daily-goals", { date: shiftDate(selectedDate, 1) });
  });
  container.querySelector("#todayBtn")?.addEventListener("click", () => {
    ctx.navigate("daily-goals", { date: todayIstIso() });
  });
  container.querySelector("#addDailyTaskBtn")?.addEventListener("click", () => {
    openTaskFormModal({ planDate: selectedDate, onSaved: () => ctx.reload() });
  });

  container.querySelector("#dailyMetaForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    try {
      await api.updateDailyPlan(selectedDate, {
        main_objective: String(fd.get("main_objective") || "").trim(),
        mood: String(fd.get("mood") || "") || null,
        target_hours: Number(fd.get("target_hours") || 6),
        notes: String(fd.get("notes") || "").trim() || null,
        reflection: String(fd.get("reflection") || "").trim() || null,
      });
      showToast("Daily plan saved.");
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}
