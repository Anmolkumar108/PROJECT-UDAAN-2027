/**
 * Shared Roadmap & Monthly Goal editing modals.
 * Ensures 100% consistent editing and two-way sync across:
 *   - 365-Day Roadmap
 *   - Monthly Goals
 *   - Weekly Planner & Dashboard
 */

import { api } from "../api.js";
import {
  CATEGORIES,
  MONTH_NAMES,
  closeModal,
  escapeHtml,
  openModal,
  optionsHtml,
  showToast,
} from "../utils.js";

const ROADMAP_STATUS_OPTIONS = ["Not Started", "In Progress", "Completed"];
const ACCENT_PRESETS = [
  "#10b981", "#14b8a6", "#06b6d4", "#22c55e",
  "#38bdf8", "#0ea5e9", "#8b5cf6", "#a78bfa",
  "#f59e0b", "#f43f5e",
];

export function openEditPhaseModal(phase, onSaved) {
  const mNum = phase.month_number;
  const mName = MONTH_NAMES[mNum - 1] || `Month ${mNum}`;
  const currentColor = phase.accent_color || "#10b981";

  openModal(
    `Edit ${mName} Plan (Month ${mNum})`,
    `
      <form id="editPhaseForm">
        <p style="font-size:12px;color:var(--text-muted);margin-bottom:14px;">
          Changes save directly to SQLite and sync immediately across <strong>365-Day Roadmap</strong>, <strong>Monthly Goals</strong>, and <strong>Dashboard</strong>.
        </p>
        <div class="form-group">
          <label class="form-label">Month Focus Title *</label>
          <input class="form-control" name="title" required maxlength="150" placeholder="e.g. FastAPI + PostgreSQL or Course Module 3" value="${escapeHtml(phase.title || "")}" />
        </div>
        <div class="form-group">
          <label class="form-label">Main Monthly Goal (Subtitle)</label>
          <input class="form-control" name="subtitle" maxlength="255" placeholder="Short summary of what you want to achieve this month..." value="${escapeHtml(phase.subtitle || "")}" />
        </div>
        <div class="form-group">
          <label class="form-label">Detailed Plan / Course Notes</label>
          <textarea class="form-control" name="description" rows="4" placeholder="Paste your course syllabus overview, goals, or revision notes...">${escapeHtml(phase.description || "")}</textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Target Study Hours</label>
            <input type="number" step="5" min="1" max="500" class="form-control mono" name="target_hours" value="${phase.target_hours ?? 150}" />
          </div>
          <div class="form-group">
            <label class="form-label">Status</label>
            <select class="form-control" name="status">${optionsHtml(ROADMAP_STATUS_OPTIONS, phase.status || "Not Started")}</select>
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Accent Color</label>
          <div class="flex flex-wrap gap-8" id="accentSwatchRow">
            ${ACCENT_PRESETS.map(
              (c) => `
              <button type="button" class="color-swatch ${c.toLowerCase() === currentColor.toLowerCase() ? "active" : ""}" data-color="${c}" style="background:${c};" title="${c}"></button>`
            ).join("")}
            <input type="color" name="accent_color" id="phaseAccentInput" value="${escapeHtml(currentColor)}" style="width:32px;height:32px;border:none;background:none;cursor:pointer;" />
          </div>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="phaseCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Month Goal</button>
        </div>
      </form>
    `,
    {
      maxWidth: "590px",
      onMount: (body) => {
        const colorInput = body.querySelector("#phaseAccentInput");
        body.querySelectorAll("[data-color]").forEach((btn) => {
          btn.addEventListener("click", () => {
            colorInput.value = btn.getAttribute("data-color");
            body.querySelectorAll("[data-color]").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
          });
        });

        body.querySelector("#phaseCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#editPhaseForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          try {
            await api.updatePhase(phase.phase_id || phase.id, {
              title: String(fd.get("title") || "").trim(),
              subtitle: String(fd.get("subtitle") || "").trim() || null,
              description: String(fd.get("description") || "").trim() || null,
              target_hours: Number(fd.get("target_hours") || 150),
              status: String(fd.get("status")),
              accent_color: String(fd.get("accent_color") || "#10b981"),
              sync_review_objective: true,
            });
            closeModal();
            showToast(`${mName} goal updated & synced everywhere!`);
            if (typeof onSaved === "function") onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}

export function openTopicFormModal({ phaseId, phaseMonth = null, topic = null, allPhases = [], onSaved }) {
  const isEdit = Boolean(topic);
  const currentPhaseId = topic?.phase_id || phaseId;
  const phaseOptions = allPhases.length
    ? allPhases
        .map(
          (p) =>
            `<option value="${p.id}" ${p.id === currentPhaseId ? "selected" : ""}>Month ${p.month_number} (${MONTH_NAMES[p.month_number - 1].slice(0, 3)}) — ${escapeHtml(p.title)}</option>`
        )
        .join("")
    : "";

  openModal(
    isEdit ? "Edit Topic / Milestone" : `Add Topic / Milestone${phaseMonth ? ` · ${MONTH_NAMES[phaseMonth - 1]}` : ""}`,
    `
      <form id="topicForm">
        <div class="form-group">
          <label class="form-label">Topic / Milestone Title *</label>
          <input class="form-control" name="title" required maxlength="200" placeholder="e.g. FastAPI Authentication (Course Module 4)" value="${escapeHtml(topic?.title || "")}" />
        </div>
        <div class="form-group">
          <label class="form-label">Lecture Notes / Resource Link / Syllabus Detail</label>
          <textarea class="form-control" name="description" rows="3" placeholder="Optional: course lecture #, YouTube link, practice notes...">${escapeHtml(topic?.description || "")}</textarea>
        </div>
        ${
          allPhases.length
            ? `
          <div class="form-group">
            <label class="form-label">Assigned Month (Move between months anytime)</label>
            <select class="form-control" name="phase_id">${phaseOptions}</select>
          </div>`
            : ""
        }
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Category</label>
            <select class="form-control" name="category">${optionsHtml(CATEGORIES, topic?.category || "Projects")}</select>
          </div>
          <div class="form-group">
            <label class="form-label">Estimated Hours</label>
            <input type="number" step="0.5" min="0" max="200" class="form-control mono" name="estimated_hours" value="${topic?.estimated_hours ?? 3}" />
          </div>
        </div>
        <div class="form-group">
          <label class="form-check">
            <input type="checkbox" name="is_milestone" ${topic?.is_milestone ? "checked" : ""} />
            <span>Mark as Key Milestone (★)</span>
          </label>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="topicCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">${isEdit ? "Save Changes" : "Add Topic"}</button>
        </div>
      </form>
    `,
    {
      maxWidth: "560px",
      onMount: (body) => {
        body.querySelector("#topicCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#topicForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          const payload = {
            title: String(fd.get("title") || "").trim(),
            description: String(fd.get("description") || "").trim() || null,
            category: String(fd.get("category")),
            estimated_hours: Number(fd.get("estimated_hours") || 2),
            is_milestone: e.target.is_milestone.checked,
          };
          const selectedPhaseId = fd.get("phase_id") ? Number(fd.get("phase_id")) : currentPhaseId;
          try {
            if (isEdit) {
              await api.updateTopic(topic.id, { ...payload, phase_id: selectedPhaseId });
              showToast(
                selectedPhaseId !== topic.phase_id
                  ? "Topic updated & moved to new month!"
                  : "Topic updated & synced!"
              );
            } else {
              await api.createTopic({ ...payload, phase_id: selectedPhaseId });
              showToast("Topic added & synced!");
            }
            closeModal();
            if (typeof onSaved === "function") onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}

export function openBulkTopicsModal({ phaseId, phaseTitle, monthNumber, onSaved }) {
  openModal(
    `Bulk Import Syllabus · ${MONTH_NAMES[monthNumber - 1]}`,
    `
      <form id="bulkTopicForm">
        <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:12px;">
          Paste your Full Stack course modules or goals for <strong>${escapeHtml(phaseTitle)}</strong> — <strong>one topic per line</strong>. They will appear in both 365-Day Roadmap and Monthly Goals immediately.
        </p>
        <div class="form-group">
          <label class="form-label">Topics List (one per line) *</label>
          <textarea class="form-control mono" name="lines" rows="8" required placeholder="SQL Joins & Subqueries&#10;PostgreSQL Setup & Indexing&#10;FastAPI Routing & Pydantic&#10;JWT Authentication Mini Project"></textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Default Category</label>
            <select class="form-control" name="category">${optionsHtml(CATEGORIES, "Projects")}</select>
          </div>
          <div class="form-group">
            <label class="form-label">Est. Hours per Topic</label>
            <input type="number" step="0.5" min="0" max="100" class="form-control mono" name="estimated_hours" value="3" />
          </div>
        </div>
        <div class="form-group">
          <label class="form-check">
            <input type="checkbox" name="is_milestone" />
            <span>Mark all imported lines as Milestones (★)</span>
          </label>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="bulkCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">Import Topics</button>
        </div>
      </form>
    `,
    {
      maxWidth: "580px",
      onMount: (body) => {
        body.querySelector("#bulkCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#bulkTopicForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          const raw = String(fd.get("lines") || "");
          const lines = raw.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
          if (!lines.length) {
            showToast("Enter at least one topic line.", "error");
            return;
          }
          try {
            const created = await api.bulkCreateTopics(phaseId, {
              lines,
              category: String(fd.get("category")),
              estimated_hours: Number(fd.get("estimated_hours") || 3),
              is_milestone: e.target.is_milestone.checked,
            });
            closeModal();
            showToast(`Imported ${created.length} topics into ${MONTH_NAMES[monthNumber - 1]}!`);
            if (typeof onSaved === "function") onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}

export function openSwapMonthsModal(allPhases, onSaved) {
  const opts = (sel) =>
    allPhases
      .map(
        (p) =>
          `<option value="${p.month_number}" ${p.month_number === sel ? "selected" : ""}>${MONTH_NAMES[p.month_number - 1]} — ${escapeHtml(p.title)}</option>`
      )
      .join("");

  openModal(
    "Swap Two Months' Plans",
    `
      <form id="swapMonthsForm">
        <p style="font-size:12.5px;color:var(--text-secondary);margin-bottom:14px;">
          Reorder your 2027 roadmap anytime to match your Full Stack course sequence! This swaps titles, descriptions, targets, topics, and reflections between the two months. Past attendance & daily tasks stay completely safe.
        </p>
        <div class="form-group">
          <label class="form-label">First Month</label>
          <select class="form-control" name="month_a">${opts(1)}</select>
        </div>
        <div class="form-group">
          <label class="form-label">Second Month</label>
          <select class="form-control" name="month_b">${opts(2)}</select>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="swapCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">Swap Plans</button>
        </div>
      </form>
    `,
    {
      maxWidth: "500px",
      onMount: (body) => {
        body.querySelector("#swapCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#swapMonthsForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          const a = Number(fd.get("month_a"));
          const b = Number(fd.get("month_b"));
          if (a === b) {
            showToast("Please pick two different months.", "error");
            return;
          }
          try {
            const res = await api.swapPhases(a, b, 2027);
            closeModal();
            showToast(res.message);
            if (typeof onSaved === "function") onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}

export function openEditWeekModal(week, onSaved) {
  openModal(
    `Edit Week ${week.week_number} Milestone`,
    `
      <form id="editWeekForm">
        <div class="form-group">
          <label class="form-label">Week Title *</label>
          <input class="form-control" name="title" required maxlength="180" value="${escapeHtml(week.title || "")}" />
        </div>
        <div class="form-group">
          <label class="form-label">Weekly Objective</label>
          <textarea class="form-control" name="objective" rows="3">${escapeHtml(week.objective || "")}</textarea>
        </div>
        <div class="form-group">
          <label class="form-label">Status</label>
          <select class="form-control" name="status">${optionsHtml(ROADMAP_STATUS_OPTIONS, week.status || "Not Started")}</select>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="wkCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Week</button>
        </div>
      </form>
    `,
    {
      maxWidth: "500px",
      onMount: (body) => {
        body.querySelector("#wkCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#editWeekForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          try {
            await api.updateWeek(week.id, {
              title: String(fd.get("title") || "").trim(),
              objective: String(fd.get("objective") || "").trim() || null,
              status: String(fd.get("status")),
            });
            closeModal();
            showToast(`Week ${week.week_number} updated & synced!`);
            if (typeof onSaved === "function") onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}
