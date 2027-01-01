import { api } from "../api.js";
import {
  escapeHtml,
  formatDateTimeIst,
  formatDurationMinutes,
  formatReadableDate,
  priorityBadge,
  showMilestoneCelebration,
  showToast,
  statusBadge,
} from "../utils.js";

export async function renderDashboard(container, ctx) {
  const data = await api.dashboard();
  ctx.updateSidebarMission(data);

  const plan = data.today_plan;
  const tasks = plan.tasks || [];
  const remainingCount = tasks.filter((t) => !t.is_completed).length;
  const completedCount = tasks.filter((t) => t.is_completed).length;
  const phase = data.current_phase;
  const attStatus = plan.attendance?.status || "PENDING";
  const targetPct = Math.min(
    data.daily_study_target_hours > 0
      ? Math.round((data.today_study_hours / data.daily_study_target_hours) * 100)
      : 0,
    100
  );

  container.innerHTML = `
    <div class="view-enter">
      <!-- Hero Welcome Banner -->
      <section class="hero-card">
        <div style="position:relative;z-index:1;">
          <div class="hero-eyebrow">
            <span>●</span>
            <span>${escapeHtml(formatReadableDate(data.current_date))} · IST</span>
            <span>·</span>
            <span>Day ${data.day_number} of ${data.total_days}</span>
          </div>
          <h2 class="hero-title">Welcome back, <span class="accent-text">${escapeHtml(data.owner_name)}</span></h2>
          <p class="hero-quote">"${escapeHtml(data.quote.quote)}" — ${escapeHtml(data.quote.author)}</p>
          <div class="flex flex-wrap items-center gap-8 mt-16">
            ${statusBadge(attStatus)}
            <span class="badge badge-category">Phase ${phase ? phase.month_number : 1}: ${escapeHtml(phase ? phase.title : "Python Completion")}</span>
            <span class="badge badge-slate">${data.days_remaining} days remaining in 2027</span>
          </div>
        </div>
        <div class="hero-ring-wrap">
          <div class="progress-ring" style="--pct:${data.overall_roadmap_percentage}%">
            <span class="progress-ring-value">${data.overall_roadmap_percentage}%</span>
          </div>
          <div>
            <div style="font-size:12px;color:var(--text-muted);font-weight:600;">ROADMAP PROGRESS</div>
            <div style="font-size:16px;font-weight:700;margin-top:2px;">${data.roadmap_completed_topics} / ${data.roadmap_total_topics}</div>
            <div style="font-size:11.5px;color:var(--text-secondary);">topics completed</div>
          </div>
        </div>
      </section>

      <!-- KPI Stats Grid -->
      <section class="grid grid-4 mt-16">
        <div class="stat-card">
          <div class="stat-label"><span>Day Counter</span><span class="accent-text">2027</span></div>
          <div class="stat-value">${data.day_number}<span style="font-size:15px;color:var(--text-muted);"> / 365</span></div>
          <div class="stat-foot">${data.days_remaining} days remaining</div>
        </div>
        <div class="stat-card">
          <div class="stat-label"><span>Attendance</span><span>${data.completed_days} Present</span></div>
          <div class="stat-value">${data.attendance_percentage}%</div>
          <div class="stat-foot">${data.partial_days} partial · ${data.absent_days} absent</div>
        </div>
        <div class="stat-card">
          <div class="stat-label"><span>Streaks</span><span>Best: ${data.longest_streak}d</span></div>
          <div class="stat-value">${data.current_streak}<span style="font-size:15px;color:var(--text-muted);"> days</span></div>
          <div class="stat-foot">Current PRESENT streak</div>
        </div>
        <div class="stat-card">
          <div class="stat-label"><span>Study Hours</span><span>Today: ${data.today_study_hours}h</span></div>
          <div class="stat-value">${data.total_study_hours}<span style="font-size:15px;color:var(--text-muted);"> hrs</span></div>
          <div class="stat-foot">Daily goal: ${data.daily_study_target_hours}h (${targetPct}%)</div>
        </div>
      </section>

      <!-- Main Asymmetric Workspace -->
      <section class="grid grid-asymmetric mt-20">
        <!-- Left: Today's Mission -->
        <div class="flex flex-col gap-16">
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Today's Mission</h3>
                <p class="card-subtitle">${escapeHtml(plan.main_objective || "Set today's main objective in Daily Goals")}</p>
              </div>
              <div class="flex gap-8">
                <button class="btn btn-secondary btn-sm" id="dashOpenDailyBtn">Open Full Plan</button>
                <button class="btn btn-primary btn-sm" id="dashQuickAddBtn">+ Add Task</button>
              </div>
            </div>

            <div class="flex items-center justify-between gap-12 mb-12" style="font-size:12.5px;">
              <span style="color:var(--text-secondary);">
                <strong>${completedCount}</strong> completed · <strong>${remainingCount}</strong> remaining
                (${plan.required_completed_count}/${plan.required_total_count} required)
              </span>
              <span class="mono accent-text" style="font-weight:700;">${plan.progress_percentage}%</span>
            </div>
            <div class="progress-bar-wrap mb-16">
              <div class="progress-bar-fill" style="width:${plan.progress_percentage}%"></div>
            </div>

            <div class="task-list" id="dashTaskList">
              ${
                tasks.length === 0
                  ? `<div class="empty-state" style="padding:28px;"><p>No tasks scheduled for today yet. Add your first task!</p></div>`
                  : tasks
                      .map(
                        (t) => `
                  <div class="task-item ${t.is_completed ? "completed" : ""}">
                    <button class="task-checkbox ${t.is_completed ? "checked" : ""}" data-toggle-task="${t.id}" aria-label="Toggle task">
                      ${t.is_completed ? `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M5 12l5 5L20 7"/></svg>` : ""}
                    </button>
                    <div class="task-content">
                      <div class="task-title">${escapeHtml(t.title)}</div>
                      <div class="task-meta">
                        <span class="badge badge-category">${escapeHtml(t.category)}</span>
                        ${priorityBadge(t.priority)}
                        <span class="badge ${t.is_required ? "badge-emerald" : "badge-slate"}">${t.is_required ? "Required" : "Optional"}</span>
                        <span class="mono">${formatDurationMinutes(t.estimated_minutes)}</span>
                      </div>
                    </div>
                  </div>`
                      )
                      .join("")
              }
            </div>
          </div>

          <!-- Daily Reflection Card -->
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Daily Reflection</h3>
                <p class="card-subtitle">Capture what clicked, blockers, and tomorrow's adjustment</p>
              </div>
              <button class="btn btn-secondary btn-sm" id="dashSaveReflectionBtn">Save Reflection</button>
            </div>
            <textarea id="dashReflectionInput" class="form-control" placeholder="Write your end-of-day reflection...">${escapeHtml(plan.reflection || "")}</textarea>
          </div>
        </div>

        <!-- Right: Progress & Activity -->
        <div class="flex flex-col gap-16">
          <!-- Current Phase -->
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Current Learning Phase</h3>
                <p class="card-subtitle">${phase ? `Month ${phase.month_number} · ${escapeHtml(phase.title)}` : "2027 Journey"}</p>
              </div>
              <button class="btn btn-ghost btn-xs" id="dashViewRoadmapBtn">Roadmap →</button>
            </div>
            ${
              phase
                ? `
                <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:12px;">${escapeHtml(phase.subtitle || "")}</p>
                <div class="flex justify-between" style="font-size:12px;margin-bottom:6px;">
                  <span>Topics completed</span>
                  <span class="mono accent-text">${phase.completed_topics}/${phase.total_topics} (${phase.progress_percentage}%)</span>
                </div>
                <div class="progress-bar-wrap mb-12">
                  <div class="progress-bar-fill" style="width:${phase.progress_percentage}%"></div>
                </div>
                <div class="flex justify-between" style="font-size:12px;margin-bottom:6px;">
                  <span>Monthly study hours</span>
                  <span class="mono">${data.monthly_progress.study_hours}h / ${data.monthly_progress.target_hours}h</span>
                </div>
                <div class="progress-bar-wrap thin">
                  <div class="progress-bar-fill sky" style="width:${Math.min((data.monthly_progress.study_hours / (data.monthly_progress.target_hours || 1)) * 100, 100)}%"></div>
                </div>`
                : `<p style="color:var(--text-muted);">No phase loaded.</p>`
            }
          </div>

          <!-- Weekly & Monthly Snapshots -->
          <div class="grid grid-2">
            <div class="card card-compact">
              <div style="font-size:11px;color:var(--text-muted);font-weight:700;text-transform:uppercase;">Week ${data.weekly_progress.week_number}</div>
              <div class="mono" style="font-size:20px;font-weight:800;margin-top:4px;">${data.weekly_progress.completion_percentage}%</div>
              <div style="font-size:11.5px;color:var(--text-secondary);margin-top:2px;">${data.weekly_progress.tasks_completed}/${data.weekly_progress.tasks_total} tasks · ${data.weekly_progress.study_hours}h</div>
              <div class="progress-bar-wrap thin mt-12"><div class="progress-bar-fill" style="width:${data.weekly_progress.completion_percentage}%"></div></div>
            </div>
            <div class="card card-compact">
              <div style="font-size:11px;color:var(--text-muted);font-weight:700;text-transform:uppercase;">${escapeHtml(data.monthly_progress.month_name)}</div>
              <div class="mono" style="font-size:20px;font-weight:800;margin-top:4px;">${data.monthly_progress.attendance_percentage}%</div>
              <div style="font-size:11.5px;color:var(--text-secondary);margin-top:2px;">Attendance · ${data.monthly_progress.present_days} Present</div>
              <div class="progress-bar-wrap thin mt-12"><div class="progress-bar-fill amber" style="width:${data.monthly_progress.attendance_percentage}%"></div></div>
            </div>
          </div>

          <!-- Upcoming Milestones -->
          <div class="card">
            <div class="card-header">
              <h3 class="card-title">Upcoming Milestones</h3>
              <span class="badge badge-emerald">${data.projects_summary.completed}/${data.projects_summary.total} Projects</span>
            </div>
            <div class="activity-list">
              ${
                data.upcoming_milestones.length === 0
                  ? `<p style="font-size:12.5px;color:var(--text-muted);">All milestones completed!</p>`
                  : data.upcoming_milestones
                      .map(
                        (m) => `
                  <div class="activity-item">
                    <div class="activity-dot topic"></div>
                    <div style="flex:1;min-width:0;">
                      <div style="font-size:13px;font-weight:600;">${escapeHtml(m.title)}</div>
                      <div style="font-size:11.5px;color:var(--text-muted);">Month ${m.month_number}: ${escapeHtml(m.phase_title)} · ${escapeHtml(m.category)}</div>
                    </div>
                  </div>`
                      )
                      .join("")
              }
            </div>
          </div>

          <!-- Recent Activity -->
          <div class="card">
            <div class="card-header">
              <h3 class="card-title">Recent Activity</h3>
            </div>
            <div class="activity-list">
              ${
                data.recent_activity.length === 0
                  ? `<div class="empty-state" style="padding:20px;"><p>Complete a task or log a study session to see live activity here.</p></div>`
                  : data.recent_activity
                      .slice(0, 6)
                      .map(
                        (a) => `
                  <div class="activity-item">
                    <div class="activity-dot ${a.type === "study_session" ? "study" : a.type === "topic_completed" ? "topic" : ""}"></div>
                    <div style="flex:1;min-width:0;">
                      <div style="font-size:12.5px;font-weight:600;">${escapeHtml(a.title)}</div>
                      <div style="font-size:11px;color:var(--text-muted);">${escapeHtml(a.meta)} · ${escapeHtml(formatDateTimeIst(a.timestamp))}</div>
                    </div>
                  </div>`
                      )
                      .join("")
              }
            </div>
          </div>
        </div>
      </section>
    </div>
  `;

  // Wire buttons
  container.querySelector("#dashOpenDailyBtn")?.addEventListener("click", () => {
    ctx.navigate("daily-goals", { date: data.current_date });
  });
  container.querySelector("#dashViewRoadmapBtn")?.addEventListener("click", () => {
    ctx.navigate("roadmap");
  });
  container.querySelector("#dashQuickAddBtn")?.addEventListener("click", () => {
    ctx.openQuickTaskModal(data.current_date, () => ctx.reload());
  });

  container.querySelectorAll("[data-toggle-task]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const id = btn.getAttribute("data-toggle-task");
      try {
        const prevStatus = attStatus;
        await api.toggleTask(id);
        const refreshed = await api.dashboard();
        const newStatus = refreshed.today_plan.attendance?.status;
        if (prevStatus !== "PRESENT" && newStatus === "PRESENT") {
          showMilestoneCelebration(
            `Day ${refreshed.day_number} Marked PRESENT`,
            "You completed all required tasks for today. Keep showing up one focused day at a time."
          );
        } else {
          showToast("Task updated — attendance recalculated.", "success");
        }
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });

  container.querySelector("#dashSaveReflectionBtn")?.addEventListener("click", async () => {
    const val = container.querySelector("#dashReflectionInput").value;
    try {
      await api.updateDailyPlan(data.current_date, { reflection: val });
      showToast("Daily reflection saved.");
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}
