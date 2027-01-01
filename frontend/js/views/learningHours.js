import { api } from "../api.js";
import { defaultScales, renderChart } from "../charts.js";
import {
  CATEGORIES,
  confirmDialog,
  escapeHtml,
  formatDurationMinutes,
  optionsHtml,
  showToast,
  todayIstIso,
} from "../utils.js";

export async function renderLearningHours(container, ctx) {
  const today = todayIstIso();
  const [summary, sessions] = await Promise.all([
    api.studySummary(today),
    api.studySessions({ limit: 80 }),
  ]);

  container.innerHTML = `
    <div class="view-enter">
      <!-- KPI Strip -->
      <div class="grid grid-4 mb-16">
        <div class="stat-card">
          <div class="stat-label">Today Logged</div>
          <div class="stat-value accent-text">${summary.today_hours}<span style="font-size:14px;color:var(--text-muted);"> / ${summary.daily_target_hours}h</span></div>
          <div class="progress-bar-wrap thin"><div class="progress-bar-fill" style="width:${summary.today_target_progress_pct}%"></div></div>
          <div class="stat-foot">Goal only — not an attendance rule</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">This Week</div>
          <div class="stat-value">${summary.week_hours}<span style="font-size:14px;color:var(--text-muted);"> hrs</span></div>
          <div class="stat-foot">Current planner week</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">This Month</div>
          <div class="stat-value">${summary.month_hours}<span style="font-size:14px;color:var(--text-muted);"> hrs</span></div>
          <div class="stat-foot">Focused deep work</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">2027 Total</div>
          <div class="stat-value">${summary.year_hours}<span style="font-size:14px;color:var(--text-muted);"> hrs</span></div>
          <div class="stat-foot">${summary.total_sessions} sessions recorded</div>
        </div>
      </div>

      <div class="grid grid-asymmetric-rev mb-20">
        <!-- Log Study Session Form -->
        <form id="studySessionForm" class="card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Log Study Session</h3>
              <p class="card-subtitle">Recording hours never auto-completes tasks.</p>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Date</label>
              <input type="date" class="form-control" name="session_date" value="${today}" required />
            </div>
            <div class="form-group">
              <label class="form-label">Category</label>
              <select class="form-control" name="category">${optionsHtml(CATEGORIES, "Python")}</select>
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">Session Title / Topic</label>
            <input class="form-control" name="title" placeholder="e.g. OOP Inheritance deep dive" />
          </div>
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Start Time (IST)</label>
              <input type="time" class="form-control mono" name="start_time" value="09:00" required />
            </div>
            <div class="form-group">
              <label class="form-label">End Time (IST)</label>
              <input type="time" class="form-control mono" name="end_time" value="11:00" required />
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">Notes</label>
            <textarea class="form-control" name="notes" placeholder="Optional takeaways or focus score..."></textarea>
          </div>
          <button type="submit" class="btn btn-primary" style="width:100%;">Save Study Session</button>
        </form>

        <!-- Daily Hours Chart -->
        <div class="card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Last 14 Days Study Hours</h3>
              <p class="card-subtitle">Compared against your ${summary.daily_target_hours}h daily focus target</p>
            </div>
          </div>
          <div class="chart-box tall">
            <canvas id="studyDailyChart"></canvas>
          </div>
        </div>
      </div>

      <!-- Recent Sessions Table -->
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">Recorded Sessions</h3>
          <span class="badge badge-slate">${sessions.length} shown</span>
        </div>
        ${
          sessions.length === 0
            ? `<div class="empty-state"><p>No study sessions logged yet. Start tracking your focused hours on the left!</p></div>`
            : `
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Category</th>
                  <th>Topic</th>
                  <th>Window</th>
                  <th>Duration</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                ${sessions
                  .map(
                    (s) => `
                  <tr>
                    <td class="mono">${s.session_date}</td>
                    <td><span class="badge badge-category">${escapeHtml(s.category)}</span></td>
                    <td>${escapeHtml(s.title || "—")}</td>
                    <td class="mono" style="color:var(--text-secondary);">${s.started_at.slice(11, 16)} → ${s.ended_at.slice(11, 16)}</td>
                    <td class="mono accent-text"><strong>${formatDurationMinutes(s.duration_minutes)}</strong></td>
                    <td><button class="icon-btn danger" data-del-session="${s.id}" title="Delete session">×</button></td>
                  </tr>`
                  )
                  .join("")}
              </tbody>
            </table>
          </div>`
        }
      </div>
    </div>
  `;

  renderChart("studyDailyChart", {
    type: "bar",
    data: {
      labels: summary.recent_daily_totals.map((d) => d.label),
      datasets: [
        {
          label: "Hours Logged",
          data: summary.recent_daily_totals.map((d) => d.hours),
          backgroundColor: "rgba(16, 185, 129, 0.72)",
          borderRadius: 6,
        },
        {
          label: `${summary.daily_target_hours}h Target`,
          type: "line",
          data: summary.recent_daily_totals.map(() => summary.daily_target_hours),
          borderColor: "rgba(245, 158, 11, 0.85)",
          borderDash: [5, 5],
          borderWidth: 2,
          pointRadius: 0,
        },
      ],
    },
    options: { scales: defaultScales },
  });

  container.querySelector("#studySessionForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    const sDate = String(fd.get("session_date"));
    const st = String(fd.get("start_time"));
    const et = String(fd.get("end_time"));
    if (et <= st) {
      showToast("End time must be later than start time.", "error");
      return;
    }
    try {
      await api.createStudySession({
        session_date: sDate,
        category: String(fd.get("category")),
        title: String(fd.get("title") || "").trim() || null,
        started_at: `${sDate}T${st}:00`,
        ended_at: `${sDate}T${et}:00`,
        notes: String(fd.get("notes") || "").trim() || null,
      });
      showToast("Study session recorded!");
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  container.querySelectorAll("[data-del-session]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ok = await confirmDialog("Delete Study Session", "Remove this logged study session?");
      if (!ok) return;
      try {
        await api.deleteStudySession(btn.getAttribute("data-del-session"));
        showToast("Study session deleted.");
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
}
