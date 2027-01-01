/**
 * UDAAN 2027 — Main SPA Controller & Router
 */

import { api } from "./api.js";
import { destroyAllCharts } from "./charts.js";
import {
  closeModal,
  errorHtml,
  escapeHtml,
  loadingHtml,
  openModal,
  showToast,
  statusBadge,
  todayIstIso,
} from "./utils.js";
import { renderDashboard } from "./views/dashboard.js";
import { openTaskFormModal, renderDailyGoals } from "./views/dailyGoals.js";
import { renderAttendance } from "./views/attendance.js";
import { renderRoadmap } from "./views/roadmap.js";
import { renderWeeklyPlanner } from "./views/weeklyPlanner.js";
import { renderMonthlyGoals } from "./views/monthlyGoals.js";
import { renderProjects } from "./views/projects.js";
import { renderLearningHours } from "./views/learningHours.js";
import { renderAnalytics } from "./views/analytics.js";
import { renderSettings } from "./views/settings.js";

const ROUTES = {
  dashboard: {
    title: "Dashboard",
    subtitle: "Your 2027 Python Full Stack Developer command center",
    render: renderDashboard,
  },
  "daily-goals": {
    title: "Daily Goals",
    subtitle: "Plan, execute, and reflect on every day of 2027",
    render: renderDailyGoals,
  },
  attendance: {
    title: "Attendance",
    subtitle: "Automated attendance tracking powered by required task completion",
    render: renderAttendance,
  },
  roadmap: {
    title: "365-Day Roadmap",
    subtitle: "12 structured months from Python OOP completion to Career Launch",
    render: renderRoadmap,
  },
  "weekly-planner": {
    title: "Weekly Planner",
    subtitle: "7-day execution overview, targets & performance report",
    render: renderWeeklyPlanner,
  },
  "monthly-goals": {
    title: "Monthly Goals",
    subtitle: "Milestones, study hours & monthly reflections",
    render: renderMonthlyGoals,
  },
  projects: {
    title: "Projects",
    subtitle: "Build and ship portfolio-ready Python, FastAPI & React apps",
    render: renderProjects,
  },
  "learning-hours": {
    title: "Learning Hours",
    subtitle: "Deep-work session tracker with 6-hour daily focus goal",
    render: renderLearningHours,
  },
  analytics: {
    title: "Analytics",
    subtitle: "Visual insights, comparisons & CSV exports",
    render: renderAnalytics,
  },
  settings: {
    title: "Settings",
    subtitle: "Preferences, reminders, SQLite backups & data safety",
    render: renderSettings,
  },
};

const state = {
  currentRoute: "dashboard",
  params: {},
  selectedDate: todayIstIso(),
  selectedWeek: null,
  selectedMonth: null,
  expandedPhaseMonth: null,
  roadmapTopicFilter: "all",
  roadmapSearch: "",
  projectFilter: "",
  analyticsFrom: "2027-01-01",
  analyticsTo: "2027-12-31",
};

function updateSidebarMission(dashData) {
  const dayEl = document.getElementById("sidebarDayText");
  const phaseEl = document.getElementById("sidebarPhaseShort");
  if (dayEl && dashData?.day_number) {
    dayEl.textContent = `Day ${dashData.day_number} / 365`;
  }
  if (phaseEl && dashData?.current_phase?.title) {
    const shortTitle = dashData.current_phase.title.split(" ").slice(0, 2).join(" ");
    phaseEl.textContent = shortTitle;
  }
}

function startIstClock() {
  const el = document.getElementById("sidebarClock");
  if (!el) return;
  const tick = () => {
    const now = new Date();
    const formatted = now.toLocaleTimeString("en-IN", {
      timeZone: "Asia/Kolkata",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: true,
    });
    el.textContent = `${formatted} IST`;
  };
  tick();
  setInterval(tick, 1000);
}

function setMobileSidebar(open) {
  document.getElementById("sidebar")?.classList.toggle("open", open);
  document.getElementById("sidebarOverlay")?.classList.toggle("open", open);
}

async function renderCurrentRoute() {
  destroyAllCharts();
  const routeDef = ROUTES[state.currentRoute] || ROUTES.dashboard;
  const main = document.getElementById("appMain");
  const titleEl = document.getElementById("pageTitle");
  const subEl = document.getElementById("pageSubtitle");

  if (titleEl) titleEl.textContent = routeDef.title;
  if (subEl) subEl.textContent = routeDef.subtitle;

  document.querySelectorAll(".nav-item").forEach((a) => {
    a.classList.toggle("active", a.getAttribute("data-route") === state.currentRoute);
  });

  main.innerHTML = loadingHtml(`Loading ${routeDef.title}...`);

  const ctx = {
    state,
    params: state.params,
    navigate,
    reload: renderCurrentRoute,
    updateSidebarMission,
    openQuickTaskModal: (dateStr, onSaved) =>
      openTaskFormModal({ planDate: dateStr || todayIstIso(), onSaved }),
  };

  try {
    await routeDef.render(main, ctx);
  } catch (err) {
    main.innerHTML = errorHtml(err.message);
    showToast(err.message, "error");
  }
}

function navigate(route, params = {}) {
  const cleanRoute = ROUTES[route] ? route : "dashboard";
  state.currentRoute = cleanRoute;
  state.params = params;
  window.location.hash = `#${cleanRoute}`;
  setMobileSidebar(false);
  renderCurrentRoute();
}

function wireGlobalSearch() {
  const input = document.getElementById("globalTaskSearch");
  if (!input) return;
  let timer = null;
  input.addEventListener("keydown", async (e) => {
    if (e.key !== "Enter") return;
    const q = input.value.trim();
    if (!q) return;
    clearTimeout(timer);
    try {
      const results = await api.searchTasks({ q, limit: 30 });
      openModal(
        `Search Results for "${q}" (${results.length})`,
        results.length === 0
          ? `<div class="empty-state"><p>No tasks found matching "${escapeHtml(q)}".</p></div>`
          : `<div class="task-list">${results
              .map(
                (t) => `
              <div class="task-item ${t.is_completed ? "completed" : ""}" style="cursor:pointer;" data-jump-date="${t.plan_date}">
                <div class="task-content">
                  <div class="task-title">${t.is_completed ? "✓ " : "○ "}${escapeHtml(t.title)}</div>
                  <div class="task-meta">
                    <span class="mono">${t.plan_date}</span>
                    <span class="badge badge-category">${escapeHtml(t.category)}</span>
                    ${statusBadge(t.is_completed ? "COMPLETED" : "PENDING")}
                  </div>
                </div>
              </div>`
              )
              .join("")}</div>`,
        {
          maxWidth: "600px",
          onMount: (body) => {
            body.querySelectorAll("[data-jump-date]").forEach((el) => {
              el.addEventListener("click", () => {
                closeModal();
                navigate("daily-goals", { date: el.getAttribute("data-jump-date") });
              });
            });
          },
        }
      );
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}

function init() {
  // Navigation links
  document.querySelectorAll(".nav-item[data-route]").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      navigate(link.getAttribute("data-route"));
    });
  });

  // Mobile sidebar toggles
  document.getElementById("menuToggleBtn")?.addEventListener("click", () => setMobileSidebar(true));
  document.getElementById("sidebarCloseBtn")?.addEventListener("click", () => setMobileSidebar(false));
  document.getElementById("sidebarOverlay")?.addEventListener("click", () => setMobileSidebar(false));

  // Modal close handlers
  document.getElementById("modalCloseBtn")?.addEventListener("click", closeModal);
  document.getElementById("modalRoot")?.addEventListener("click", (e) => {
    if (e.target.id === "modalRoot") closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeModal();
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      document.getElementById("globalTaskSearch")?.focus();
    }
  });

  // Topbar quick add task
  document.getElementById("quickAddTaskTopBtn")?.addEventListener("click", () => {
    openTaskFormModal({
      planDate: state.currentRoute === "daily-goals" ? state.selectedDate : todayIstIso(),
      onSaved: renderCurrentRoute,
    });
  });

  wireGlobalSearch();
  startIstClock();

  // Initial route from hash
  const initialHash = window.location.hash.replace("#", "").trim();
  state.currentRoute = ROUTES[initialHash] ? initialHash : "dashboard";
  renderCurrentRoute();

  window.addEventListener("hashchange", () => {
    const next = window.location.hash.replace("#", "").trim();
    if (ROUTES[next] && next !== state.currentRoute) {
      state.currentRoute = next;
      state.params = {};
      renderCurrentRoute();
    }
  });
}

document.addEventListener("DOMContentLoaded", init);
