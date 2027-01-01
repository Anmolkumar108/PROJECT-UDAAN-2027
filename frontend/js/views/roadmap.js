import { api } from "../api.js";
import {
  confirmDialog,
  escapeHtml,
  showToast,
  statusBadge,
  todayIstIso,
} from "../utils.js";
import {
  openBulkTopicsModal,
  openEditPhaseModal,
  openEditWeekModal,
  openSwapMonthsModal,
  openTopicFormModal,
} from "./roadmapModals.js";

export async function renderRoadmap(container, ctx) {
  const data = await api.roadmap(2027);
  const phases = data.phases || [];
  const currentMonth = Number(todayIstIso().split("-")[1]);
  const activePhase = phases.find((p) => p.month_number === currentMonth);
  if (activePhase) ctx.updateSidebarMission({ current_phase: activePhase });
  const expanded = ctx.state.expandedPhaseMonth !== null ? ctx.state.expandedPhaseMonth : currentMonth;
  const topicFilter = ctx.state.roadmapTopicFilter || "all";
  const searchQuery = (ctx.state.roadmapSearch || "").trim().toLowerCase();

  container.innerHTML = `
    <div class="view-enter">
      <!-- Editable Course-Flexible Hero -->
      <section class="hero-card mb-16">
        <div style="position:relative;z-index:1;">
          <div class="hero-eyebrow">FULLY EDITABLE 2027 CURRICULUM</div>
          <h2 class="hero-title">My Custom Full Stack Roadmap</h2>
          <p class="hero-quote">Customize any month, swap months to match your Full Stack course order, bulk-import your syllabus, edit/move topics, or clear a month anytime. Everything stays 100% synced with <strong>Monthly Goals</strong> and <strong>Dashboard</strong>.</p>
          <div class="flex flex-wrap gap-8 mt-12">
            <button class="btn btn-secondary btn-sm" id="rmSwapMonthsBtn">⇄ Swap Months</button>
            <button class="btn btn-ghost btn-sm" id="rmExpandAllBtn">${expanded === "all" ? "Collapse All" : "Expand All Months"}</button>
          </div>
        </div>
        <div class="hero-ring-wrap">
          <div class="progress-ring" style="--pct:${data.overall_percentage}%">
            <span class="progress-ring-value">${data.overall_percentage}%</span>
          </div>
          <div>
            <div style="font-size:12px;color:var(--text-muted);font-weight:600;">TOPICS DONE</div>
            <div class="mono" style="font-size:18px;font-weight:800;">${data.completed_topics} / ${data.total_topics}</div>
            <div style="font-size:11.5px;color:var(--text-secondary);">12 phases · 52 weeks</div>
          </div>
        </div>
      </section>

      <!-- Quick Filter & Search Bar -->
      <div class="card card-compact mb-16">
        <div class="flex flex-wrap justify-between items-center gap-12">
          <div class="tabs-row">
            <button class="tab-btn ${topicFilter === "all" ? "active" : ""}" data-rm-filter="all">All Topics</button>
            <button class="tab-btn ${topicFilter === "pending" ? "active" : ""}" data-rm-filter="pending">Pending</button>
            <button class="tab-btn ${topicFilter === "completed" ? "active" : ""}" data-rm-filter="completed">Completed</button>
            <button class="tab-btn ${topicFilter === "milestones" ? "active" : ""}" data-rm-filter="milestones">★ Milestones</button>
          </div>
          <input type="text" id="rmSearchInput" class="form-control" style="width:240px;" placeholder="Filter months or topics..." value="${escapeHtml(ctx.state.roadmapSearch || "")}" />
        </div>
      </div>

      <!-- 12 Editable Monthly Phases -->
      <div class="flex flex-col gap-12" id="roadmapPhases">
        ${phases
          .map((phase) => {
            const isOpen = expanded === "all" || phase.month_number === expanded;
            const visibleTopics = (phase.topics || []).filter((t) => {
              if (topicFilter === "pending" && t.is_completed) return false;
              if (topicFilter === "completed" && !t.is_completed) return false;
              if (topicFilter === "milestones" && !t.is_milestone) return false;
              if (searchQuery) {
                const hay = `${t.title} ${t.category} ${t.description || ""} ${phase.title} ${phase.subtitle || ""}`.toLowerCase();
                if (!hay.includes(searchQuery)) return false;
              }
              return true;
            });

            if (searchQuery) {
              const phaseMatch = `${phase.title} ${phase.subtitle || ""} ${phase.description || ""}`.toLowerCase().includes(searchQuery);
              if (!phaseMatch && visibleTopics.length === 0) return "";
            }

            return `
          <div class="phase-card ${isOpen ? "expanded" : ""}" data-phase-month="${phase.month_number}">
            <div class="phase-header" data-toggle-phase="${phase.month_number}">
              <div class="flex items-center gap-12" style="min-width:0;flex:1;">
                <div class="phase-month-badge" style="border-color:${phase.accent_color}66;background:${phase.accent_color}1f;">
                  <span class="m-label">M${String(phase.month_number).padStart(2, "0")}</span>
                  <span class="m-num">${phase.month_number}</span>
                </div>
                <div style="min-width:0;flex:1;">
                  <div class="flex flex-wrap items-center gap-8">
                    <strong style="font-size:15.5px;">${escapeHtml(phase.title)}</strong>
                    ${statusBadge(phase.status)}
                    <span class="badge badge-category">${phase.milestones_completed}/${phase.milestones_total} milestones</span>
                  </div>
                  <div style="font-size:12.5px;color:var(--text-muted);margin-top:3px;">${escapeHtml(phase.subtitle || "Click edit to set this month's goal")}</div>
                </div>
              </div>
              <div class="flex items-center gap-12" style="flex-shrink:0;">
                <button class="icon-btn" data-edit-phase="${phase.id}" title="Edit month goal & title">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                </button>
                <div style="width:140px;text-align:right;">
                  <div class="mono" style="font-size:12.5px;font-weight:700;color:var(--emerald-300);margin-bottom:5px;">${phase.completed_topics}/${phase.total_topics} · ${phase.progress_percentage}%</div>
                  <div class="progress-bar-wrap thin"><div class="progress-bar-fill" style="width:${phase.progress_percentage}%"></div></div>
                </div>
              </div>
            </div>

            ${
              isOpen
                ? `
              <div class="phase-body">
                <p style="font-size:13px;color:var(--text-secondary);padding:14px 0 12px;line-height:1.55;">${escapeHtml(phase.description || "No detailed notes yet — click 'Edit Month Goal' to customize this phase for your course.")}</p>
                <div class="flex flex-wrap justify-between items-center gap-8 mb-12">
                  <div class="flex flex-wrap gap-8 items-center">
                    <span class="badge badge-slate">Target: ${phase.target_hours}h</span>
                    <span class="badge badge-sky">Logged: ${phase.study_hours_logged}h</span>
                  </div>
                  <div class="flex flex-wrap gap-6">
                    <button class="btn btn-secondary btn-xs" data-edit-phase="${phase.id}">Edit Month Goal</button>
                    <button class="btn btn-secondary btn-xs" data-bulk-topic="${phase.id}">Bulk Import</button>
                    <button class="btn btn-secondary btn-xs" data-sync-daily="${phase.id}" title="Update future daily objectives in this month">Sync → Daily Plans</button>
                    <button class="btn btn-secondary btn-xs" data-month-goals="${phase.month_number}">Monthly Goals →</button>
                    <button class="btn btn-primary btn-xs" data-add-topic="${phase.id}">+ Add Topic</button>
                    ${phase.topics.length ? `<button class="btn btn-danger btn-xs" data-clear-phase="${phase.id}">Clear Topics</button>` : ""}
                  </div>
                </div>

                <!-- Topics Checklist -->
                <div class="task-list mb-16">
                  ${
                    visibleTopics.length === 0
                      ? `<div class="empty-state" style="padding:22px;"><p>${phase.topics.length === 0 ? "Blank slate! Click '+ Add Topic' or 'Bulk Import' to enter your course syllabus." : "No topics match the current filter."}</p></div>`
                      : visibleTopics
                          .map(
                            (topic) => `
                        <div class="task-item ${topic.is_completed ? "completed" : ""}">
                          <button class="task-checkbox ${topic.is_completed ? "checked" : ""}" data-toggle-topic="${topic.id}" data-done="${topic.is_completed}">
                            ${topic.is_completed ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5L20 7"/></svg>` : ""}
                          </button>
                          <div class="task-content">
                            <div class="task-title">${topic.is_milestone ? `<span style="color:#fbbf24;margin-right:4px;">★</span>` : ""}${escapeHtml(topic.title)}</div>
                            ${topic.description ? `<div style="font-size:12px;color:var(--text-secondary);margin-top:3px;">${escapeHtml(topic.description)}</div>` : ""}
                            <div class="task-meta">
                              <span class="badge badge-category">${escapeHtml(topic.category)}</span>
                              ${topic.is_milestone ? `<span class="badge badge-amber">Milestone</span>` : ""}
                              <span class="mono">${topic.estimated_hours}h est.</span>
                            </div>
                          </div>
                          <div class="task-actions">
                            <button class="icon-btn" data-edit-topic="${topic.id}" data-phase-id="${phase.id}" title="Edit or move topic">
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                            </button>
                            <button class="icon-btn danger" data-delete-topic="${topic.id}" title="Delete topic">
                              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg>
                            </button>
                          </div>
                        </div>`
                          )
                          .join("")
                  }
                </div>

                <!-- Weekly Milestones Strip -->
                <div style="font-size:12px;font-weight:700;color:var(--text-muted);text-transform:uppercase;margin-bottom:8px;">Weekly Milestones</div>
                <div class="grid grid-2">
                  ${phase.weeks
                    .map(
                      (w) => `
                    <div class="card card-compact" style="background:var(--bg-surface-2);">
                      <div class="flex justify-between items-center gap-8" style="margin-bottom:6px;">
                        <strong style="font-size:13px;">Week ${w.week_number}: ${escapeHtml(w.title)}</strong>
                        <div class="flex gap-6 items-center">
                          <button class="icon-btn" style="width:26px;height:26px;" data-edit-week="${w.id}" title="Edit week milestone">
                            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="width:13px;height:13px;"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                          </button>
                          <button class="btn btn-ghost btn-xs" data-open-week="${w.week_number}">Plan →</button>
                        </div>
                      </div>
                      <p style="font-size:12px;color:var(--text-muted);">${escapeHtml(w.objective || "")}</p>
                      <div class="flex justify-between items-center mt-12" style="font-size:11px;color:var(--text-secondary);">
                        <span>${w.start_date} → ${w.end_date}</span>
                        <span class="mono">${w.completed_topics}/${w.total_topics}</span>
                      </div>
                    </div>`
                    )
                    .join("")}
                </div>
              </div>`
                : ""
            }
          </div>`;
          })
          .join("")}
      </div>
    </div>
  `;

  // Wire top controls
  container.querySelector("#rmSwapMonthsBtn")?.addEventListener("click", () => {
    openSwapMonthsModal(phases, () => ctx.reload());
  });
  container.querySelector("#rmExpandAllBtn")?.addEventListener("click", () => {
    ctx.state.expandedPhaseMonth = expanded === "all" ? currentMonth : "all";
    ctx.reload();
  });
  container.querySelectorAll("[data-rm-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      ctx.state.roadmapTopicFilter = btn.getAttribute("data-rm-filter");
      ctx.reload();
    });
  });
  container.querySelector("#rmSearchInput")?.addEventListener("input", (e) => {
    ctx.state.roadmapSearch = e.target.value;
    clearTimeout(window.__rmSearchDebounce);
    window.__rmSearchDebounce = setTimeout(() => {
      ctx.reload();
    }, 260);
  });

  // Expand/collapse phases
  container.querySelectorAll("[data-toggle-phase]").forEach((hdr) => {
    hdr.addEventListener("click", (e) => {
      if (e.target.closest("[data-edit-phase]")) return;
      const m = Number(hdr.getAttribute("data-toggle-phase"));
      ctx.state.expandedPhaseMonth = ctx.state.expandedPhaseMonth === m ? -1 : m;
      ctx.reload();
    });
  });

  // Edit phase modal (both header icon and body button)
  container.querySelectorAll("[data-edit-phase]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      const pid = Number(btn.getAttribute("data-edit-phase"));
      const phase = phases.find((p) => p.id === pid);
      if (phase) openEditPhaseModal(phase, () => ctx.reload());
    });
  });

  // Bulk import topics
  container.querySelectorAll("[data-bulk-topic]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const pid = Number(btn.getAttribute("data-bulk-topic"));
      const phase = phases.find((p) => p.id === pid);
      if (phase) {
        openBulkTopicsModal({
          phaseId: phase.id,
          phaseTitle: phase.title,
          monthNumber: phase.month_number,
          onSaved: () => ctx.reload(),
        });
      }
    });
  });

  // Clear month topics
  container.querySelectorAll("[data-clear-phase]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const pid = Number(btn.getAttribute("data-clear-phase"));
      const phase = phases.find((p) => p.id === pid);
      if (!phase) return;
      const ok = await confirmDialog(
        `Clear ${phase.title} Topics?`,
        `This deletes all ${phase.topics.length} topics in Month ${phase.month_number} so you can enter your own Full Stack course syllabus cleanly. Monthly goals & past attendance remain safe.`,
        "Clear Topics"
      );
      if (!ok) return;
      try {
        const res = await api.clearPhaseTopics(pid);
        showToast(res.message);
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });

  // Sync phase focus to future daily plan objectives
  container.querySelectorAll("[data-sync-daily]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const pid = Number(btn.getAttribute("data-sync-daily"));
      const phase = phases.find((p) => p.id === pid);
      if (!phase) return;
      const ok = await confirmDialog(
        "Sync to Future Daily Plans?",
        `Update main objectives for upcoming days in Month ${phase.month_number} to match '${phase.title}' and its current topics? Past days, completed tasks, and attendance are NEVER changed.`,
        "Sync Objectives",
        false
      );
      if (!ok) return;
      try {
        const res = await api.applyPhaseToDaily(pid);
        showToast(res.message);
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });

  // Navigate to Monthly Goals or Weekly Planner
  container.querySelectorAll("[data-month-goals]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.stopPropagation();
      ctx.navigate("monthly-goals", { month: Number(btn.getAttribute("data-month-goals")) });
    });
  });
  container.querySelectorAll("[data-open-week]").forEach((btn) => {
    btn.addEventListener("click", () => {
      ctx.navigate("weekly-planner", { week: Number(btn.getAttribute("data-open-week")) });
    });
  });

  // Edit week milestone
  container.querySelectorAll("[data-edit-week]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const wid = Number(btn.getAttribute("data-edit-week"));
      let found = null;
      for (const p of phases) {
        const w = (p.weeks || []).find((x) => x.id === wid);
        if (w) { found = w; break; }
      }
      if (found) openEditWeekModal(found, () => ctx.reload());
    });
  });

  // Toggle, Add, Edit, Delete topic
  container.querySelectorAll("[data-toggle-topic]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.getAttribute("data-toggle-topic");
      const currentlyDone = btn.getAttribute("data-done") === "true";
      try {
        await api.updateTopic(id, { is_completed: !currentlyDone });
        showToast(!currentlyDone ? "Topic marked completed & synced!" : "Topic marked incomplete.");
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
  container.querySelectorAll("[data-add-topic]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const pid = Number(btn.getAttribute("data-add-topic"));
      const phase = phases.find((p) => p.id === pid);
      openTopicFormModal({
        phaseId: pid,
        phaseMonth: phase?.month_number,
        allPhases: phases,
        onSaved: () => ctx.reload(),
      });
    });
  });
  container.querySelectorAll("[data-edit-topic]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const tid = Number(btn.getAttribute("data-edit-topic"));
      const pid = Number(btn.getAttribute("data-phase-id"));
      const phase = phases.find((p) => p.id === pid);
      const topic = phase?.topics?.find((t) => t.id === tid);
      if (topic) {
        openTopicFormModal({
          phaseId: pid,
          phaseMonth: phase?.month_number,
          topic,
          allPhases: phases,
          onSaved: () => ctx.reload(),
        });
      }
    });
  });
  container.querySelectorAll("[data-delete-topic]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ok = await confirmDialog("Delete Roadmap Topic", "Remove this topic from both 365-Day Roadmap and Monthly Goals?");
      if (!ok) return;
      try {
        await api.deleteTopic(btn.getAttribute("data-delete-topic"));
        showToast("Topic removed & synced.");
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
}
