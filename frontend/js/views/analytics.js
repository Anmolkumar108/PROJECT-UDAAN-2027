import { api } from "../api.js";
import { defaultScales, renderChart } from "../charts.js";
import { escapeHtml } from "../utils.js";

export async function renderAnalytics(container, ctx) {
  const dateFrom = ctx.state.analyticsFrom || "2027-01-01";
  const dateTo = ctx.state.analyticsTo || "2027-12-31";
  const data = await api.analytics(dateFrom, dateTo);
  const s = data.summary;
  const dist = data.yearly_attendance_distribution;

  container.innerHTML = `
    <div class="view-enter">
      <!-- Date Filter & CSV Export Bar -->
      <div class="card card-compact mb-16">
        <div class="flex flex-wrap justify-between items-center gap-12">
          <form id="analyticsFilterForm" class="flex flex-wrap items-center gap-8">
            <label style="font-size:12px;color:var(--text-muted);font-weight:600;">Range:</label>
            <input type="date" class="form-control mono" name="date_from" style="width:auto;" min="2027-01-01" max="2027-12-31" value="${dateFrom}" />
            <span style="color:var(--text-muted);">→</span>
            <input type="date" class="form-control mono" name="date_to" style="width:auto;" min="2027-01-01" max="2027-12-31" value="${dateTo}" />
            <button type="submit" class="btn btn-primary btn-sm">Apply</button>
          </form>
          <div class="flex gap-8">
            <a href="/api/analytics/export/attendance.csv?date_from=${dateFrom}&date_to=${dateTo}" class="btn btn-secondary btn-sm">Export Attendance CSV</a>
            <a href="/api/analytics/export/tasks.csv?date_from=${dateFrom}&date_to=${dateTo}" class="btn btn-secondary btn-sm">Export Tasks CSV</a>
          </div>
        </div>
      </div>

      <!-- Summary KPIs -->
      <div class="grid grid-5 mb-20">
        <div class="stat-card">
          <div class="stat-label">Attendance</div>
          <div class="stat-value accent-text">${s.attendance_percentage}%</div>
          <div class="stat-foot">${s.present_days}P / ${s.eligible_days} eligible</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Current Streak</div>
          <div class="stat-value">${s.current_streak}d</div>
          <div class="stat-foot">Longest: ${s.longest_streak}d</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Total Hours</div>
          <div class="stat-value">${s.total_study_hours}h</div>
          <div class="stat-foot">Avg/active day: ${s.avg_study_hours_per_active_day}h</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Tasks Completed</div>
          <div class="stat-value">${s.tasks_completed}</div>
          <div class="stat-foot">${s.task_completion_percentage}% of ${s.tasks_total}</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Roadmap</div>
          <div class="stat-value">${s.roadmap_completion_percentage}%</div>
          <div class="stat-foot">2027 curriculum</div>
        </div>
      </div>

      <!-- Charts Row 1 -->
      <div class="grid grid-2 mb-16">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Yearly Attendance Distribution</h3></div>
          <div class="chart-box"><canvas id="attDistChart"></canvas></div>
        </div>
        <div class="card">
          <div class="card-header"><h3 class="card-title">Monthly Attendance Breakdown</h3></div>
          <div class="chart-box"><canvas id="monthlyAttChart"></canvas></div>
        </div>
      </div>

      <!-- Charts Row 2 -->
      <div class="grid grid-2 mb-16">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Weekly Learning Hours</h3></div>
          <div class="chart-box"><canvas id="weeklyHoursChart"></canvas></div>
        </div>
        <div class="card">
          <div class="card-header"><h3 class="card-title">Daily Task Completion %</h3></div>
          <div class="chart-box"><canvas id="dailyTaskChart"></canvas></div>
        </div>
      </div>

      <!-- Charts Row 3 -->
      <div class="grid grid-2 mb-20">
        <div class="card">
          <div class="card-header"><h3 class="card-title">Roadmap Phase Completion</h3></div>
          <div class="chart-box"><canvas id="roadmapPhaseChart"></canvas></div>
        </div>
        <div class="card">
          <div class="card-header"><h3 class="card-title">Monthly Performance Comparison</h3></div>
          <div class="chart-box"><canvas id="monthlyCompareChart"></canvas></div>
        </div>
      </div>

      <!-- Category Table -->
      <div class="card">
        <div class="card-header"><h3 class="card-title">Category-wise Learning Progress</h3></div>
        <div class="table-wrap">
          <table class="data-table">
            <thead>
              <tr>
                <th>Category</th>
                <th>Completed Tasks</th>
                <th>Total Tasks</th>
                <th>Completion %</th>
                <th>Study Hours</th>
              </tr>
            </thead>
            <tbody>
              ${data.category_progress
                .map(
                  (c) => `
                <tr>
                  <td><span class="badge badge-category">${escapeHtml(c.category)}</span></td>
                  <td class="mono">${c.tasks_completed}</td>
                  <td class="mono">${c.tasks_total}</td>
                  <td style="min-width:140px;">
                    <div class="flex items-center gap-8">
                      <div class="progress-bar-wrap thin" style="flex:1;"><div class="progress-bar-fill" style="width:${c.completion_percentage}%"></div></div>
                      <span class="mono" style="font-size:11.5px;">${c.completion_percentage}%</span>
                    </div>
                  </td>
                  <td class="mono accent-text">${c.study_hours}h</td>
                </tr>`
                )
                .join("")}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;

  renderChart("attDistChart", {
    type: "doughnut",
    data: {
      labels: ["Present", "Partial", "Absent", "In Progress", "Upcoming"],
      datasets: [
        {
          data: [dist.present, dist.partial, dist.absent, dist.pending, dist.upcoming],
          backgroundColor: ["#10b981", "#f59e0b", "#ef4444", "#38bdf8", "#334155"],
          borderWidth: 0,
        },
      ],
    },
    options: { cutout: "66%" },
  });

  renderChart("monthlyAttChart", {
    type: "bar",
    data: {
      labels: data.monthly_attendance.map((m) => m.month),
      datasets: [
        { label: "Present", data: data.monthly_attendance.map((m) => m.present), backgroundColor: "#10b981", borderRadius: 4 },
        { label: "Partial", data: data.monthly_attendance.map((m) => m.partial), backgroundColor: "#f59e0b", borderRadius: 4 },
        { label: "Absent", data: data.monthly_attendance.map((m) => m.absent), backgroundColor: "#ef4444", borderRadius: 4 },
      ],
    },
    options: { scales: { x: { ...defaultScales.x, stacked: true }, y: { ...defaultScales.y, stacked: true } } },
  });

  renderChart("weeklyHoursChart", {
    type: "bar",
    data: {
      labels: data.weekly_study_hours.map((w) => w.label),
      datasets: [
        { label: "Hours", data: data.weekly_study_hours.map((w) => w.hours), backgroundColor: "rgba(56,189,248,0.75)", borderRadius: 5 },
      ],
    },
    options: { scales: defaultScales },
  });

  renderChart("dailyTaskChart", {
    type: "line",
    data: {
      labels: data.daily_task_completion.map((d) => d.label),
      datasets: [
        {
          label: "Completion %",
          data: data.daily_task_completion.map((d) => d.completion_percentage),
          borderColor: "#10b981",
          backgroundColor: "rgba(16,185,129,0.14)",
          fill: true,
          tension: 0.35,
          pointRadius: 2.5,
        },
      ],
    },
    options: { scales: { ...defaultScales, y: { ...defaultScales.y, max: 100 } } },
  });

  renderChart("roadmapPhaseChart", {
    type: "bar",
    data: {
      labels: data.roadmap_phase_completion.map((p) => p.month),
      datasets: [
        {
          label: "Topic Completion %",
          data: data.roadmap_phase_completion.map((p) => p.percentage),
          backgroundColor: "rgba(52,211,153,0.78)",
          borderRadius: 5,
        },
      ],
    },
    options: { scales: { ...defaultScales, y: { ...defaultScales.y, max: 100 } } },
  });

  renderChart("monthlyCompareChart", {
    type: "line",
    data: {
      labels: data.monthly_comparison.map((m) => m.month),
      datasets: [
        { label: "Study Hours", data: data.monthly_comparison.map((m) => m.study_hours), borderColor: "#38bdf8", tension: 0.3 },
        { label: "Attendance %", data: data.monthly_comparison.map((m) => m.attendance_percentage), borderColor: "#10b981", tension: 0.3 },
      ],
    },
    options: { scales: defaultScales },
  });

  container.querySelector("#analyticsFilterForm")?.addEventListener("submit", (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    ctx.state.analyticsFrom = String(fd.get("date_from"));
    ctx.state.analyticsTo = String(fd.get("date_to"));
    ctx.reload();
  });
}
