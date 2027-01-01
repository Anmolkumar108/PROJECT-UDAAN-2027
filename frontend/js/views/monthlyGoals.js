import { api } from "../api.js";
import {
  MONTH_NAMES,
  confirmDialog,
  escapeHtml,
  showToast,
  statusBadge,
  todayIstIso,
} from "../utils.js";
import {
  openBulkTopicsModal,
  openEditPhaseModal,
  openSwapMonthsModal,
  openTopicFormModal,
} from "./roadmapModals.js";

export async function renderMonthlyGoals(container, ctx) {
  const month = ctx.params?.month || ctx.state.selectedMonth || Number(todayIstIso().split("-")[1]);
  ctx.state.selectedMonth = month;

  const [report, roadmapData] = await Promise.all([
    api.monthReport(month),
    api.roadmap(2027),
  ]);
  const allPhases = roadmapData.phases || [];
  const currentMonth = Number(todayIstIso().split("-")[1]);
  if (month === currentMonth) {
    ctx.updateSidebarMission({ current_phase: { title: report.title } });
  }
  const hoursPct = Math.min(Math.round((report.study_hours / (report.target_hours || 1)) * 100), 100);

  container.innerHTML = `
    <div class="view-enter">
      <!-- Month Picker Strip -->
      <div class="card card-compact mb-16">
        <div class="flex flex-wrap justify-between items-center gap-12">
          <div class="tabs-row">
            ${MONTH_NAMES.map(
              (name, idx) => `
              <button class="tab-btn ${idx + 1 === month ? "active" : ""}" data-select-month="${idx + 1}">
                ${name.slice(0, 3)}
              </button>`
            ).join("")}
          </div>
          <div class="flex gap-6">
            <button class="btn btn-secondary btn-xs" id="mgSwapMonthsBtn">⇄ Swap Months</button>
            <button class="btn btn-ghost btn-xs" id="mgOpenRoadmapBtn">365-Day Roadmap →</button>
          </div>
        </div>
      </div>

      <!-- Month Header Card (Editable & Synced with 365-Day Roadmap) -->
      <section class="hero-card mb-16">
        <div style="position:relative;z-index:1;">
          <div class="hero-eyebrow">MONTH ${month} OF 12 · ${escapeHtml(report.month_name.toUpperCase())} 2027 · SYNCED WITH ROADMAP</div>
          <h2 class="hero-title">${escapeHtml(report.title)}</h2>
          <p class="hero-quote">${escapeHtml(report.description || report.subtitle || "Customize this month's goal to match your Full Stack course.")}</p>
          <div class="flex flex-wrap items-center gap-8 mt-12">
            ${statusBadge(report.status)}
            <span class="badge badge-category">${report.milestones.filter((m) => m.is_completed).length}/${report.milestones.length} Milestones Done</span>
            <button class="btn btn-primary btn-xs" id="mgEditMonthBtn">Edit Month Goal</button>
            <button class="btn btn-secondary btn-xs" id="mgSyncDailyBtn" title="Update upcoming daily objectives to match this month">Sync → Daily Plans</button>
          </div>
        </div>
        <div class="hero-ring-wrap">
          <div class="progress-ring" style="--pct:${report.topic_completion_percentage}%">
            <span class="progress-ring-value">${report.topic_completion_percentage}%</span>
          </div>
          <div>
            <div style="font-size:11.5px;color:var(--text-muted);font-weight:600;">TOPICS</div>
            <div class="mono" style="font-size:18px;font-weight:800;">${report.completed_topics} / ${report.total_topics}</div>
          </div>
        </div>
      </section>

      <!-- KPIs -->
      <div class="grid grid-4 mb-20">
        <div class="stat-card">
          <div class="stat-label">Study Hours</div>
          <div class="stat-value">${report.study_hours}<span style="font-size:14px;color:var(--text-muted);"> / ${report.target_hours}h</span></div>
          <div class="progress-bar-wrap thin"><div class="progress-bar-fill sky" style="width:${hoursPct}%"></div></div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Attendance</div>
          <div class="stat-value accent-text">${report.attendance_percentage}%</div>
          <div class="stat-foot">${report.present_days}P · ${report.partial_days}Pa · ${report.absent_days}A</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Daily Tasks Done</div>
          <div class="stat-value">${report.tasks_completed}<span style="font-size:14px;color:var(--text-muted);"> / ${report.tasks_total}</span></div>
          <div class="stat-foot">Across ${report.month_name}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Month Rating</div>
          <div class="stat-value">${report.rating ? `${report.rating}/5` : "—"}</div>
          <div class="stat-foot">Self evaluation</div>
        </div>
      </div>

      <div class="grid grid-asymmetric">
        <!-- Planned Topics & Milestones (Full Add / Edit / Move / Bulk / Delete / Clear) -->
        <div class="card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Monthly Topics & Milestones</h3>
              <p class="card-subtitle">Add, edit, move to another month, bulk-import, or remove — synced live with 365-Day Roadmap.</p>
            </div>
            <div class="flex flex-wrap gap-6">
              <button class="btn btn-secondary btn-xs" id="mgBulkImportBtn">Bulk Import</button>
              <button class="btn btn-primary btn-xs" id="addMilestoneBtn">+ Add Topic</button>
              ${report.topics.length ? `<button class="btn btn-danger btn-xs" id="mgClearTopicsBtn">Clear All</button>` : ""}
            </div>
          </div>
          <div class="task-list">
            ${
              report.topics.length === 0
                ? `<div class="empty-state" style="padding:28px;"><p>No topics set for ${escapeHtml(report.month_name)} yet. Click <strong>+ Add Topic</strong> or <strong>Bulk Import</strong> to add your Full Stack course syllabus!</p></div>`
                : report.topics
                    .map(
                      (t) => `
                  <div class="task-item ${t.is_completed ? "completed" : ""}">
                    <button class="task-checkbox ${t.is_completed ? "checked" : ""}" data-toggle-mtopic="${t.id}" data-done="${t.is_completed}">
                      ${t.is_completed ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5L20 7"/></svg>` : ""}
                    </button>
                    <div class="task-content">
                      <div class="task-title">${t.is_milestone ? `<span style="color:#fbbf24;margin-right:4px;">★</span>` : ""}${escapeHtml(t.title)}</div>
                      ${t.description ? `<div style="font-size:12px;color:var(--text-secondary);margin-top:3px;">${escapeHtml(t.description)}</div>` : ""}
                      <div class="task-meta">
                        <span class="badge badge-category">${escapeHtml(t.category)}</span>
                        ${t.is_milestone ? `<span class="badge badge-amber">Milestone</span>` : ""}
                        <span class="mono">${t.estimated_hours}h</span>
                      </div>
                    </div>
                    <div class="task-actions">
                      <button class="icon-btn" data-edit-mtopic="${t.id}" title="Edit or move topic to another month">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                      </button>
                      <button class="icon-btn danger" data-delete-mtopic="${t.id}" title="Delete topic">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>
                      </button>
                    </div>
                  </div>`
                    )
                    .join("")
            }
          </div>
        </div>

        <!-- Monthly Reflection Form -->
        <form id="monthlyReviewForm" class="card">
          <div class="card-header">
            <h3 class="card-title">${escapeHtml(report.month_name)} Reflection</h3>
            <button type="submit" class="btn btn-primary btn-sm">Save Month</button>
          </div>
          <div class="form-group">
            <label class="form-label">Main Learning Objectives <span style="color:var(--emerald-400);font-weight:500;">(syncs with Roadmap subtitle)</span></label>
            <textarea class="form-control" name="main_objectives">${escapeHtml(report.main_objectives || "")}</textarea>
          </div>
          <div class="form-group">
            <label class="form-label">Key Wins</label>
            <textarea class="form-control" name="wins" placeholder="Projects finished, breakthroughs, streaks...">${escapeHtml(report.wins || "")}</textarea>
          </div>
          <div class="form-group">
            <label class="form-label">Challenges & Adjustments</label>
            <textarea class="form-control" name="challenges" placeholder="Topics that need extra revision...">${escapeHtml(report.challenges || "")}</textarea>
          </div>
          <div class="form-group">
            <label class="form-label">Monthly Reflection</label>
            <textarea class="form-control" name="reflection" placeholder="Honest end-of-month review...">${escapeHtml(report.reflection || "")}</textarea>
          </div>
          <div class="form-group" style="margin-bottom:0;">
            <label class="form-label">Overall Rating (1–5)</label>
            <select class="form-control" name="rating" style="width:160px;">
              <option value="">Unrated</option>
              ${[1, 2, 3, 4, 5].map((r) => `<option value="${r}" ${report.rating === r ? "selected" : ""}>${r} / 5</option>`).join("")}
            </select>
          </div>
        </form>
      </div>
    </div>
  `;

  container.querySelectorAll("[data-select-month]").forEach((btn) => {
    btn.addEventListener("click", () => {
      ctx.navigate("monthly-goals", { month: Number(btn.getAttribute("data-select-month")) });
    });
  });

  container.querySelector("#mgOpenRoadmapBtn")?.addEventListener("click", () => {
    ctx.state.expandedPhaseMonth = month;
    ctx.navigate("roadmap");
  });

  container.querySelector("#mgSwapMonthsBtn")?.addEventListener("click", () => {
    openSwapMonthsModal(allPhases, () => ctx.reload());
  });

  container.querySelector("#mgEditMonthBtn")?.addEventListener("click", () => {
    openEditPhaseModal(report, () => ctx.reload());
  });

  container.querySelector("#mgSyncDailyBtn")?.addEventListener("click", async () => {
    const ok = await confirmDialog(
      "Sync to Future Daily Plans?",
      `Update main objectives for upcoming days in ${report.month_name} to match '${report.title}' and its current topics? Past attendance & completed tasks will NOT change.`,
      "Sync Objectives",
      false
    );
    if (!ok) return;
    try {
      const res = await api.applyPhaseToDaily(report.phase_id);
      showToast(res.message);
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  container.querySelector("#mgBulkImportBtn")?.addEventListener("click", () => {
    openBulkTopicsModal({
      phaseId: report.phase_id,
      phaseTitle: report.title,
      monthNumber: month,
      onSaved: () => ctx.reload(),
    });
  });

  container.querySelector("#mgClearTopicsBtn")?.addEventListener("click", async () => {
    const ok = await confirmDialog(
      `Clear All ${report.month_name} Topics?`,
      `Remove all ${report.topics.length} topics from ${report.month_name} in both Monthly Goals and 365-Day Roadmap?`,
      "Clear Topics"
    );
    if (!ok) return;
    try {
      const res = await api.clearPhaseTopics(report.phase_id);
      showToast(res.message);
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  container.querySelector("#addMilestoneBtn")?.addEventListener("click", () => {
    openTopicFormModal({
      phaseId: report.phase_id,
      phaseMonth: month,
      allPhases,
      onSaved: () => ctx.reload(),
    });
  });

  container.querySelectorAll("[data-toggle-mtopic]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.getAttribute("data-toggle-mtopic");
      const done = btn.getAttribute("data-done") === "true";
      try {
        await api.updateTopic(id, { is_completed: !done });
        showToast("Topic updated & synced with 365-Day Roadmap!");
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });

  container.querySelectorAll("[data-edit-mtopic]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const tid = Number(btn.getAttribute("data-edit-mtopic"));
      const topic = report.topics.find((t) => t.id === tid);
      if (topic) {
        openTopicFormModal({
          phaseId: report.phase_id,
          phaseMonth: month,
          topic,
          allPhases,
          onSaved: () => ctx.reload(),
        });
      }
    });
  });

  container.querySelectorAll("[data-delete-mtopic]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ok = await confirmDialog("Delete Topic", "Remove this topic from both Monthly Goals and 365-Day Roadmap?");
      if (!ok) return;
      try {
        await api.deleteTopic(btn.getAttribute("data-delete-mtopic"));
        showToast("Topic deleted & synced.");
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });

  container.querySelector("#monthlyReviewForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const ratingRaw = fd.get("rating");
    try {
      await api.updateMonthReview(month, {
        main_objectives: String(fd.get("main_objectives") || "").trim() || null,
        wins: String(fd.get("wins") || "").trim() || null,
        challenges: String(fd.get("challenges") || "").trim() || null,
        reflection: String(fd.get("reflection") || "").trim() || null,
        rating: ratingRaw ? Number(ratingRaw) : null,
      });
      showToast(`${report.month_name} review saved & synced with Roadmap!`);
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}
