import { api } from "../api.js";
import {
  MONTH_NAMES,
  escapeHtml,
  formatDateTimeIst,
  formatDurationMinutes,
  formatReadableDate,
  openModal,
  showToast,
  statusBadge,
  todayIstIso,
} from "../utils.js";

export async function renderAttendance(container, ctx) {
  const data = await api.attendance();
  const records = data.records || [];
  const byDate = new Map(records.map((r) => [r.record_date, r]));
  const selectedToday = todayIstIso();

  container.innerHTML = `
    <div class="view-enter">
      <!-- Summary Metrics -->
      <section class="grid grid-5 mb-16">
        <div class="stat-card">
          <div class="stat-label">Attendance %</div>
          <div class="stat-value accent-text">${data.attendance_percentage}%</div>
          <div class="stat-foot">Weighted: ${data.weighted_attendance_percentage}%</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Present Days</div>
          <div class="stat-value" style="color:var(--emerald-400);">${data.present_days}</div>
          <div class="stat-foot">All required done</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Partial Days</div>
          <div class="stat-value" style="color:#fbbf24;">${data.partial_days}</div>
          <div class="stat-foot">Some required done</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Absent Days</div>
          <div class="stat-value" style="color:#f87171;">${data.absent_days}</div>
          <div class="stat-foot">Eligible: ${data.eligible_days} days</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Streaks</div>
          <div class="stat-value">${data.current_streak}d</div>
          <div class="stat-foot">Longest: ${data.longest_streak} days</div>
        </div>
      </section>

      <!-- Calendar Card -->
      <section class="card">
        <div class="card-header">
          <div>
            <h3 class="card-title">2027 Yearly Attendance Calendar</h3>
            <p class="card-subtitle">Click any date to inspect its exact tasks, completion timestamps, and study minutes.</p>
          </div>
          <div class="flex flex-wrap gap-8 items-center">
            <div class="legend-row">
              <span><span class="legend-dot" style="background:rgba(16,185,129,0.85);"></span>Present</span>
              <span><span class="legend-dot" style="background:rgba(245,158,11,0.82);"></span>Partial</span>
              <span><span class="legend-dot" style="background:rgba(239,68,68,0.8);"></span>Absent</span>
              <span><span class="legend-dot" style="background:rgba(56,189,248,0.4);"></span>Today</span>
              <span><span class="legend-dot" style="background:rgba(71,85,105,0.4);"></span>Upcoming</span>
            </div>
            <a href="/api/analytics/export/attendance.csv" class="btn btn-secondary btn-sm">Export CSV</a>
          </div>
        </div>

        <div class="year-calendar-grid">
          ${MONTH_NAMES.map((mName, mIdx) => renderMonthGrid(mName, mIdx, byDate, selectedToday)).join("")}
        </div>
      </section>
    </div>
  `;

  container.querySelectorAll("[data-att-date]").forEach((cell) => {
    cell.addEventListener("click", async () => {
      const dateStr = cell.getAttribute("data-att-date");
      try {
        const detail = await api.attendanceDay(dateStr);
        const att = detail.attendance;
        const plan = detail.plan;
        const tasks = plan?.tasks || [];

        openModal(
          `Attendance · ${formatReadableDate(dateStr)}`,
          `
            <div class="flex flex-wrap items-center justify-between gap-12 mb-16">
              <div class="flex items-center gap-8">
                ${statusBadge(att.status)}
                <span class="badge badge-category">Day ${plan?.day_number || "—"} / 365</span>
              </div>
              <span class="mono" style="font-size:12.5px;color:var(--emerald-300);">${att.completion_percentage}% required complete</span>
            </div>

            <div class="grid grid-3 mb-16">
              <div class="card card-compact">
                <div style="font-size:11px;color:var(--text-muted);">REQUIRED</div>
                <div class="mono" style="font-size:18px;font-weight:700;">${att.required_completed} / ${att.required_total}</div>
              </div>
              <div class="card card-compact">
                <div style="font-size:11px;color:var(--text-muted);">OPTIONAL</div>
                <div class="mono" style="font-size:18px;font-weight:700;">${att.optional_completed} / ${att.optional_total}</div>
              </div>
              <div class="card card-compact">
                <div style="font-size:11px;color:var(--text-muted);">STUDY TIME</div>
                <div class="mono" style="font-size:18px;font-weight:700;">${formatDurationMinutes(att.study_minutes)}</div>
              </div>
            </div>

            <div style="font-size:12px;color:var(--text-muted);margin-bottom:12px;">
              First completed: ${escapeHtml(formatDateTimeIst(att.first_completed_at))} ·
              Last completed: ${escapeHtml(formatDateTimeIst(att.last_completed_at))}
            </div>

            ${plan?.main_objective ? `<div style="padding:10px 12px;border-radius:8px;background:var(--bg-surface-2);margin-bottom:12px;font-size:12.5px;"><strong>Objective:</strong> ${escapeHtml(plan.main_objective)}</div>` : ""}

            <div class="task-list">
              ${
                tasks.length === 0
                  ? `<p style="color:var(--text-muted);font-size:12.5px;">No tasks recorded for this day.</p>`
                  : tasks
                      .map(
                        (t) => `
                  <div class="task-item ${t.is_completed ? "completed" : ""}">
                    <div class="task-content">
                      <div class="task-title">${t.is_completed ? "✓ " : "○ "}${escapeHtml(t.title)}</div>
                      <div class="task-meta">
                        <span class="badge badge-category">${escapeHtml(t.category)}</span>
                        <span class="badge ${t.is_required ? "badge-emerald" : "badge-slate"}">${t.is_required ? "Required" : "Optional"}</span>
                        ${t.completed_at ? `<span>${escapeHtml(formatDateTimeIst(t.completed_at))}</span>` : ""}
                      </div>
                    </div>
                  </div>`
                      )
                      .join("")
              }
            </div>

            <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
              <button class="btn btn-primary btn-sm" id="attOpenPlanBtn">Edit Day in Daily Goals</button>
            </div>
          `,
          {
            maxWidth: "600px",
            onMount: (body) => {
              body.querySelector("#attOpenPlanBtn")?.addEventListener("click", () => {
                document.getElementById("modalRoot").classList.add("hidden");
                ctx.navigate("daily-goals", { date: dateStr });
              });
            },
          }
        );
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
}

function renderMonthGrid(monthName, monthIdx, byDate, selectedToday) {
  const daysInMonth = new Date(2027, monthIdx + 1, 0).getDate();
  const firstDow = (new Date(Date.UTC(2027, monthIdx, 1)).getUTCDay() + 6) % 7; // Mon=0..Sun=6

  let presentCount = 0;
  let cells = "";
  for (let i = 0; i < firstDow; i++) {
    cells += `<div class="day-cell empty"></div>`;
  }
  for (let d = 1; d <= daysInMonth; d++) {
    const mm = String(monthIdx + 1).padStart(2, "0");
    const dd = String(d).padStart(2, "0");
    const dateStr = `2027-${mm}-${dd}`;
    const rec = byDate.get(dateStr);
    const st = rec?.status || "UPCOMING";
    if (st === "PRESENT") presentCount++;
    const title = `${dateStr} — ${st} (${rec?.required_completed || 0}/${rec?.required_total || 0} required)`;
    cells += `<button type="button" class="day-cell status-${st} ${dateStr === selectedToday ? "selected" : ""}" data-att-date="${dateStr}" title="${escapeHtml(title)}">${d}</button>`;
  }

  return `
    <div class="month-mini-card">
      <div class="month-mini-header">
        <span>${monthName}</span>
        <span class="mono" style="font-size:11px;color:var(--emerald-400);">${presentCount}/${daysInMonth}</span>
      </div>
      <div class="weekday-row">
        <span>M</span><span>T</span><span>W</span><span>T</span><span>F</span><span>S</span><span>S</span>
      </div>
      <div class="day-cells-grid">${cells}</div>
    </div>
  `;
}
