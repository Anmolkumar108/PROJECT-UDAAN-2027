/**
 * UDAAN 2027 — Shared UI Utilities, Formatting, Modals, Toasts & Confirmations
 */

export const CATEGORIES = [
  "Python",
  "OOP",
  "DSA",
  "SQL",
  "FastAPI",
  "Backend",
  "HTML",
  "CSS",
  "JavaScript",
  "React",
  "Projects",
  "English",
  "Interview Preparation",
  "Revision",
];

export const PRIORITIES = ["Low", "Medium", "High", "Critical"];
export const PROJECT_STATUSES = ["Planned", "In Progress", "Completed"];
export const MOODS = ["Focused", "Motivated", "Steady", "Challenged", "Tired", "Reflective"];

export const MONTH_NAMES = [
  "January", "February", "March", "April", "May", "June",
  "July", "August", "September", "October", "November", "December",
];

export function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

export function todayIstIso() {
  const parts = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  }).formatToParts(new Date());
  const map = Object.fromEntries(parts.map((p) => [p.type, p.value]));
  const iso = `${map.year}-${map.month}-${map.day}`;
  if (iso < "2027-01-01") return "2027-01-01";
  if (iso > "2027-12-31") return "2027-12-31";
  return iso;
}

export function formatReadableDate(dateStr) {
  if (!dateStr) return "";
  const [y, m, d] = dateStr.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  return dt.toLocaleDateString("en-IN", {
    weekday: "short",
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  });
}

export function formatDateTimeIst(isoStr) {
  if (!isoStr) return "—";
  const dt = new Date(isoStr);
  if (Number.isNaN(dt.getTime())) return isoStr;
  return dt.toLocaleString("en-IN", {
    timeZone: "Asia/Kolkata",
    day: "numeric",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function formatDurationMinutes(minutes) {
  const m = Math.max(0, Number(minutes || 0));
  const h = Math.floor(m / 60);
  const rem = m % 60;
  if (h === 0) return `${rem}m`;
  if (rem === 0) return `${h}h`;
  return `${h}h ${rem}m`;
}

export function formatBytes(bytes) {
  const b = Number(bytes || 0);
  if (b < 1024) return `${b} B`;
  if (b < 1024 * 1024) return `${(b / 1024).toFixed(1)} KB`;
  return `${(b / (1024 * 1024)).toFixed(2)} MB`;
}

export function statusBadge(status) {
  const s = String(status || "").toUpperCase();
  const map = {
    PRESENT: ["badge-present", "Present"],
    PARTIAL: ["badge-partial", "Partial"],
    ABSENT: ["badge-absent", "Absent"],
    PENDING: ["badge-pending", "In Progress"],
    UPCOMING: ["badge-upcoming", "Upcoming"],
    COMPLETED: ["badge-completed", "Completed"],
    "IN PROGRESS": ["badge-in-progress", "In Progress"],
    PLANNED: ["badge-planned", "Planned"],
    "NOT STARTED": ["badge-upcoming", "Not Started"],
  };
  const [cls, label] = map[s] || ["badge-slate", status || "—"];
  return `<span class="badge ${cls}">${escapeHtml(label)}</span>`;
}

export function priorityBadge(priority) {
  const p = String(priority || "Medium").toLowerCase();
  const cls =
    p === "critical" ? "badge-critical" :
    p === "high" ? "badge-amber" :
    p === "medium" ? "badge-sky" : "badge-slate";
  return `<span class="badge ${cls}">${escapeHtml(priority)}</span>`;
}

export function weekNumberForDateStr(dateStr) {
  const [y, m, d] = dateStr.split("-").map(Number);
  const target = Date.UTC(y, m - 1, d);
  const start = Date.UTC(2027, 0, 1);
  if (target <= start) return 1;
  const end = Date.UTC(2027, 11, 31);
  if (target >= end) return 52;
  const diffDays = Math.floor((target - start) / 86400000);
  return Math.min(Math.max(Math.floor(diffDays / 7) + 1, 1), 52);
}

export function showToast(message, type = "success", durationMs = 3200) {
  const container = document.getElementById("toastContainer");
  if (!container) return;
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  const icon = type === "success" ? "✓" : type === "error" ? "!" : "i";
  el.innerHTML = `<strong style="font-family:var(--font-mono)">[${icon}]</strong><span>${escapeHtml(message)}</span>`;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transform = "translateY(8px)";
    el.style.transition = "all 0.2s ease";
    setTimeout(() => el.remove(), 220);
  }, durationMs);
}

export function openModal(title, bodyHtml, { maxWidth = "560px", onMount } = {}) {
  const root = document.getElementById("modalRoot");
  const container = document.getElementById("modalContainer");
  const titleEl = document.getElementById("modalTitle");
  const bodyEl = document.getElementById("modalBody");
  if (!root || !container || !titleEl || !bodyEl) return;

  container.style.maxWidth = maxWidth;
  titleEl.textContent = title;
  bodyEl.innerHTML = bodyHtml;
  root.classList.remove("hidden");

  if (typeof onMount === "function") onMount(bodyEl);
}

export function closeModal() {
  const root = document.getElementById("modalRoot");
  if (root) root.classList.add("hidden");
}

export function confirmDialog(title, message, confirmLabel = "Delete", isDanger = true) {
  return new Promise((resolve) => {
    openModal(
      title,
      `
        <p style="color:var(--text-secondary); line-height:1.6; margin-bottom:20px;">${escapeHtml(message)}</p>
        <div class="flex gap-8" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="confirmCancelBtn">Cancel</button>
          <button type="button" class="btn ${isDanger ? "btn-danger" : "btn-primary"}" id="confirmOkBtn">${escapeHtml(confirmLabel)}</button>
        </div>
      `,
      {
        maxWidth: "430px",
        onMount: (body) => {
          const cancelBtn = body.querySelector("#confirmCancelBtn");
          const okBtn = body.querySelector("#confirmOkBtn");
          cancelBtn.addEventListener("click", () => {
            closeModal();
            resolve(false);
          });
          okBtn.addEventListener("click", () => {
            closeModal();
            resolve(true);
          });
        },
      }
    );
  });
}

export function showMilestoneCelebration(title, message) {
  openModal(
    "Milestone Reached!",
    `
      <div style="text-align:center; padding:10px 4px;">
        <div style="width:60px;height:60px;margin:0 auto 14px;border-radius:50%;display:grid;place-items:center;background:rgba(16,185,129,0.16);border:1px solid rgba(16,185,129,0.4);font-size:26px;color:var(--emerald-300);">★</div>
        <h4 style="font-size:18px;font-weight:800;margin-bottom:8px;">${escapeHtml(title)}</h4>
        <p style="color:var(--text-secondary);margin-bottom:20px;">${escapeHtml(message)}</p>
        <button class="btn btn-primary" id="celebrateOkBtn">Keep Building</button>
      </div>
    `,
    {
      maxWidth: "420px",
      onMount: (body) => body.querySelector("#celebrateOkBtn").addEventListener("click", closeModal),
    }
  );
}

export function loadingHtml(text = "Loading...") {
  return `<div class="loading-state"><div class="spinner"></div><p>${escapeHtml(text)}</p></div>`;
}

export function errorHtml(msg) {
  return `<div class="error-state"><p style="color:#fca5a5;font-weight:600;">Unable to load data</p><p>${escapeHtml(msg)}</p></div>`;
}

export function optionsHtml(items, selected) {
  return items
    .map(
      (item) =>
        `<option value="${escapeHtml(item)}" ${item === selected ? "selected" : ""}>${escapeHtml(item)}</option>`
    )
    .join("");
}
