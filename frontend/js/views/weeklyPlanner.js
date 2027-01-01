import { api } from "../api.js";
import {
  escapeHtml,
  showToast,
  statusBadge,
  todayIstIso,
  weekNumberForDateStr,
} from "../utils.js";

export async function renderWeeklyPlanner(container, ctx) {
  const wk = ctx.params?.week || ctx.state.selectedWeek || weekNumberForDateStr(todayIstIso());
  ctx.state.selectedWeek = wk;

  const report = await api.weekReport(wk);
  const targets = report.targets || [];

  container.innerHTML = `
    <div class="view-enter">
      <!-- Week Switcher -->
      <div class="card card-compact mb-16">
        <div class="flex flex-wrap items-center justify-between gap-12">
          <div class="flex items-center gap-8">
            <button class="btn btn-secondary btn-sm" id="prevWeekBtn" ${wk <= 1 ? "disabled" : ""}>← Prev Week</button>
            <select id="weekSelector" class="form-control mono" style="width:auto;">
              ${Array.from({ length: 52 }, (_, i) => i + 1)
                .map((n) => `<option value="${n}" ${n === wk ? "selected" : ""}>Week ${n}</option>`)
                .join("")}
            </select>
            <button class="btn btn-secondary btn-sm" id="nextWeekBtn" ${wk >= 52 ? "disabled" : ""}>Next Week →</button>
          </div>
          <div class="flex items-center gap-8">
            <span class="badge badge-category">${report.start_date} → ${report.end_date}</span>
            ${report.phase_title ? `<span class="badge badge-emerald">${escapeHtml(report.phase_title)}</span>` : ""}
          </div>
        </div>
      </div>

      <!-- Weekly Performance Report KPIs -->
      <div class="grid grid-5 mb-16">
        <div class="stat-card">
          <div class="stat-label">Completion</div>
          <div class="stat-value accent-text">${report.completion_percentage}%</div>
          <div class="stat-foot">${report.completed_tasks}/${report.total_tasks} tasks</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Pending Tasks</div>
          <div class="stat-value">${report.pending_tasks}</div>
          <div class="stat-foot">Required: ${report.required_completed}/${report.required_total}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Study Hours</div>
          <div class="stat-value">${report.study_hours}<span style="font-size:14px;color:var(--text-muted);">h</span></div>
          <div class="stat-foot">Weekly logged total</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Attendance</div>
          <div class="stat-value">${report.attendance_percentage}%</div>
          <div class="stat-foot">${report.present_days}P · ${report.partial_days}Pa · ${report.absent_days}A</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Self Rating</div>
          <div class="stat-value">${report.rating ? `${report.rating}/5` : "—"}</div>
          <div class="stat-foot">Weekly performance</div>
        </div>
      </div>

      <!-- 7-Day Task Grid -->
      <div class="card mb-20">
        <div class="card-header">
          <div>
            <h3 class="card-title">Week ${wk}: ${escapeHtml(report.week_title)}</h3>
            <p class="card-subtitle">${escapeHtml(report.main_objective || "")}</p>
          </div>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Day</th>
                <th>Main Objective</th>
                <th>Attendance</th>
                <th>Tasks</th>
                <th>Progress</th>
                <th>Hours</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              ${report.days
                .map(
                  (d) => `
                <tr>
                  <td class="mono">${d.plan_date}</td>
                  <td><strong>${escapeHtml(d.day_name)}</strong> <span style="color:var(--text-muted);font-size:11px;">D${d.day_number}</span></td>
                  <td style="max-width:300px;color:var(--text-secondary);">${escapeHtml(d.main_objective || "—")}</td>
                  <td>${statusBadge(d.attendance_status)}</td>
                  <td class="mono">${d.completed_tasks}/${d.total_tasks}</td>
                  <td style="min-width:110px;">
                    <div class="progress-bar-wrap thin"><div class="progress-bar-fill" style="width:${d.completion_percentage}%"></div></div>
                  </td>
                  <td class="mono">${d.study_hours}h</td>
                  <td><button class="btn btn-ghost btn-xs" data-open-date="${d.plan_date}">Open →</button></td>
                </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>

      <!-- Targets & Reflection -->
      <div class="grid grid-2">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Weekly Targets</h3>
            <button class="btn btn-secondary btn-sm" id="addTargetBtn">+ Add Target</button>
          </div>
          <div class="task-list" id="weeklyTargetsList">
            ${
              targets.length === 0
                ? `<p style="color:var(--text-muted);font-size:12.5px;">Add 3–5 concrete outcomes you want to hit this week.</p>`
                : targets
                    .map(
                      (t, idx) => `
                <div class="task-item ${t.completed ? "completed" : ""}">
                  <button class="task-checkbox ${t.completed ? "checked" : ""}" data-toggle-target="${idx}">
                    ${t.completed ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5L20 7"/></svg>` : ""}
                  </button>
                  <div class="task-content"><div class="task-title">${escapeHtml(t.title)}</div></div>
                  <button class="icon-btn danger" data-remove-target="${idx}" title="Remove target">×</button>
                </div>`
                    )
                    .join("")
            }
          </div>
          <div class="flex gap-8 mt-12">
            <input type="text" id="newTargetInput" class="form-control" placeholder="New weekly target..." />
            <button class="btn btn-primary btn-sm" id="saveNewTargetBtn">Add</button>
          </div>
        </div>

        <form id="weeklyReviewForm" class="card">
          <div class="card-header">
            <h3 class="card-title">Weekly Reflection Report</h3>
            <button type="submit" class="btn btn-primary btn-sm">Save Report</button>
          </div>
          <div class="form-group">
            <label class="form-label">Weekly Main Objective</label>
            <input class="form-control" name="main_objective" value="${escapeHtml(report.main_objective || "")}" />
          </div>
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Wins & Achievements</label>
              <textarea class="form-control" name="wins" placeholder="What did you ship or master?">${escapeHtml(report.wins || "")}</textarea>
            </div>
            <div class="form-group">
              <label class="form-label">Challenges & Blockers</label>
              <textarea class="form-control" name="challenges" placeholder="What slowed you down?">${escapeHtml(report.challenges || "")}</textarea>
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">Overall Reflection</label>
            <textarea class="form-control" name="reflection" placeholder="Key lessons to carry into next week...">${escapeHtml(report.reflection || "")}</textarea>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label">Week Rating (1–5)</label>
            <select class="form-control" name="rating" style="width:160px;">
              <option value="">Unrated</option>
              ${[1, 2, 3, 4, 5].map((r) => `<option value="${r}" ${report.rating === r ? "selected" : ""}>${r} / 5</option>`).join("")}
            </select>
          </div>
        </form>
      </div>
    </div>
  `;

  container.querySelector("#prevWeekBtn")?.addEventListener("click", () => {
    if (wk > 1) ctx.navigate("weekly-planner", { week: wk - 1 });
  });
  container.querySelector("#nextWeekBtn")?.addEventListener("click", () => {
    if (wk < 52) ctx.navigate("weekly-planner", { week: wk + 1 });
  });
  container.querySelector("#weekSelector")?.addEventListener("change", (e) => {
    ctx.navigate("weekly-planner", { week: Number(e.target.value) });
  });
  container.querySelectorAll("[data-open-date]").forEach((btn) => {
    btn.addEventListener("click", () => {
      ctx.navigate("daily-goals", { date: btn.getAttribute("data-open-date") });
    });
  });

  async function saveTargets(updatedTargets) {
    try {
      await api.updateWeekReview(wk, { targets: updatedTargets });
      showToast("Weekly targets updated.");
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  }

  const addTargetFn = () => {
    const inp = container.querySelector("#newTargetInput");
    const title = inp.value.trim();
    if (!title) return;
    saveTargets([...targets, { title, completed: false }]);
  };
  container.querySelector("#addTargetBtn")?.addEventListener("click", () => container.querySelector("#newTargetInput").focus());
  container.querySelector("#saveNewTargetBtn")?.addEventListener("click", addTargetFn);
  container.querySelector("#newTargetInput")?.addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); addTargetFn(); }
  });
  container.querySelectorAll("[data-toggle-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.getAttribute("data-toggle-target"));
      const next = targets.map((t, i) => (i === idx ? { ...t, completed: !t.completed } : t));
      saveTargets(next);
    });
  });
  container.querySelectorAll("[data-remove-target]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idx = Number(btn.getAttribute("data-remove-target"));
      saveTargets(targets.filter((_, i) => i !== idx));
    });
  });

  container.querySelector("#weeklyReviewForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const ratingRaw = fd.get("rating");
    try {
      await api.updateWeekReview(wk, {
        main_objective: String(fd.get("main_objective") || "").trim(),
        wins: String(fd.get("wins") || "").trim() || null,
        challenges: String(fd.get("challenges") || "").trim() || null,
        reflection: String(fd.get("reflection") || "").trim() || null,
        rating: ratingRaw ? Number(ratingRaw) : null,
      });
      showToast("Weekly performance report saved.");
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}
