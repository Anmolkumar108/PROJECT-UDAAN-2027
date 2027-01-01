/**
 * UDAAN 2027 — Fetch API Client
 */

const API_BASE = "/api";

async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const config = {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  };

  if (config.body && typeof config.body !== "string") {
    config.body = JSON.stringify(config.body);
  }

  let response;
  try {
    response = await fetch(url, config);
  } catch (err) {
    throw new Error("Network error — make sure the UDAAN 2027 backend server is running.");
  }

  if (response.status === 204) return null;

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json();
  } else {
    data = await response.text();
  }

  if (!response.ok) {
    const detail =
      (data && (data.detail || data.message)) ||
      (typeof data === "string" && data) ||
      `Request failed (${response.status})`;
    const errorMsg = Array.isArray(detail)
      ? detail.map((d) => `${d.loc?.slice(-1)[0] || "field"}: ${d.msg}`).join("; ")
      : String(detail);
    throw new Error(errorMsg);
  }

  return data;
}

export const api = {
  get: (path) => request(path, { method: "GET" }),
  post: (path, body) => request(path, { method: "POST", body }),
  put: (path, body) => request(path, { method: "PUT", body }),
  patch: (path, body) => request(path, { method: "PATCH", body }),
  delete: (path) => request(path, { method: "DELETE" }),

  // Grouped helpers
  health: () => request("/health"),
  dashboard: () => request("/dashboard"),
  meta: () => request("/dashboard/meta"),

  roadmap: (year = 2027) => request(`/roadmap?year=${year}`),
  updatePhase: (id, body) => request(`/roadmap/phases/${id}`, { method: "PATCH", body }),
  swapPhases: (monthA, monthB, year = 2027) =>
    request("/roadmap/phases/swap", { method: "POST", body: { month_a: monthA, month_b: monthB, year } }),
  bulkCreateTopics: (phaseId, body) =>
    request(`/roadmap/phases/${phaseId}/topics/bulk`, { method: "POST", body }),
  clearPhaseTopics: (phaseId) =>
    request(`/roadmap/phases/${phaseId}/topics`, { method: "DELETE" }),
  applyPhaseToDaily: (phaseId) =>
    request(`/roadmap/phases/${phaseId}/apply-to-daily`, { method: "POST" }),
  updateWeek: (id, body) => request(`/roadmap/weeks/${id}`, { method: "PATCH", body }),
  createTopic: (body) => request("/roadmap/topics", { method: "POST", body }),
  updateTopic: (id, body) => request(`/roadmap/topics/${id}`, { method: "PATCH", body }),
  deleteTopic: (id) => request(`/roadmap/topics/${id}`, { method: "DELETE" }),

  dailyPlan: (dateStr) => request(`/daily-plans/${dateStr}`),
  updateDailyPlan: (dateStr, body) => request(`/daily-plans/${dateStr}`, { method: "PUT", body }),

  searchTasks: (params) => {
    const qs = new URLSearchParams();
    Object.entries(params || {}).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.set(k, String(v));
    });
    return request(`/tasks?${qs.toString()}`);
  },
  createTask: (body) => request("/tasks", { method: "POST", body }),
  updateTask: (id, body) => request(`/tasks/${id}`, { method: "PATCH", body }),
  toggleTask: (id) => request(`/tasks/${id}/toggle`, { method: "POST" }),
  deleteTask: (id) => request(`/tasks/${id}`, { method: "DELETE" }),

  attendance: (params = {}) => {
    const qs = new URLSearchParams({ year: "2027", ...params });
    return request(`/attendance?${qs.toString()}`);
  },
  attendanceDay: (dateStr) => request(`/attendance/${dateStr}`),

  weeksList: () => request("/weekly?year=2027"),
  weekReport: (wk) => request(`/weekly/${wk}?year=2027`),
  updateWeekReview: (wk, body) => request(`/weekly/${wk}?year=2027`, { method: "PUT", body }),

  monthsList: () => request("/monthly?year=2027"),
  monthReport: (m) => request(`/monthly/${m}?year=2027`),
  updateMonthReview: (m, body) => request(`/monthly/${m}?year=2027`, { method: "PUT", body }),

  projects: (status = "") => request(`/projects${status ? `?status=${encodeURIComponent(status)}` : ""}`),
  createProject: (body) => request("/projects", { method: "POST", body }),
  updateProject: (id, body) => request(`/projects/${id}`, { method: "PATCH", body }),
  deleteProject: (id) => request(`/projects/${id}`, { method: "DELETE" }),

  studySessions: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "") qs.set(k, String(v));
    });
    return request(`/study-sessions?${qs.toString()}`);
  },
  studySummary: (refDate = "") => request(`/study-sessions/summary${refDate ? `?ref_date=${refDate}` : ""}`),
  createStudySession: (body) => request("/study-sessions", { method: "POST", body }),
  updateStudySession: (id, body) => request(`/study-sessions/${id}`, { method: "PATCH", body }),
  deleteStudySession: (id) => request(`/study-sessions/${id}`, { method: "DELETE" }),

  analytics: (dateFrom = "", dateTo = "") => {
    const qs = new URLSearchParams({ year: "2027" });
    if (dateFrom) qs.set("date_from", dateFrom);
    if (dateTo) qs.set("date_to", dateTo);
    return request(`/analytics?${qs.toString()}`);
  },

  settings: () => request("/settings"),
  updateSettings: (settingsMap) => request("/settings", { method: "PUT", body: { settings: settingsMap } }),
  createBackup: () => request("/settings/backup", { method: "POST" }),
  exportJson: () => request("/settings/export-json", { method: "POST" }),
  reseedMissing: () => request("/settings/reseed-missing-days", { method: "POST" }),
};
