import { api } from "../api.js";
import {
  PROJECT_STATUSES,
  closeModal,
  confirmDialog,
  escapeHtml,
  openModal,
  optionsHtml,
  showToast,
  statusBadge,
} from "../utils.js";

function openProjectModal(project, onSaved) {
  const isEdit = Boolean(project);
  openModal(
    isEdit ? "Edit Project" : "New Project",
    `
      <form id="projectForm">
        <div class="form-group">
          <label class="form-label">Project Name *</label>
          <input class="form-control" name="name" required placeholder="e.g. TaskFlow FastAPI + React" value="${escapeHtml(project?.name || "")}" />
        </div>
        <div class="form-group">
          <label class="form-label">Description</label>
          <textarea class="form-control" name="description" placeholder="What problem does this project solve?">${escapeHtml(project?.description || "")}</textarea>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Tech Stack (comma separated)</label>
            <input class="form-control" name="tech_stack" placeholder="Python, FastAPI, PostgreSQL, React" value="${escapeHtml(project?.tech_stack || "")}" />
          </div>
          <div class="form-group">
            <label class="form-label">Status</label>
            <select class="form-control" name="status">${optionsHtml(PROJECT_STATUSES, project?.status || "Planned")}</select>
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Start Date</label>
            <input type="date" class="form-control" name="start_date" value="${project?.start_date || ""}" />
          </div>
          <div class="form-group">
            <label class="form-label">Target Completion Date</label>
            <input type="date" class="form-control" name="target_date" value="${project?.target_date || ""}" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">GitHub Repository URL</label>
            <input type="url" class="form-control" name="github_url" placeholder="https://github.com/..." value="${escapeHtml(project?.github_url || "")}" />
          </div>
          <div class="form-group">
            <label class="form-label">Live Deployment URL</label>
            <input type="url" class="form-control" name="live_url" placeholder="https://..." value="${escapeHtml(project?.live_url || "")}" />
          </div>
        </div>
        <div class="form-group">
          <label class="form-label">Project Notes</label>
          <textarea class="form-control" name="notes" placeholder="Architecture decisions, TODOs, deployment notes...">${escapeHtml(project?.notes || "")}</textarea>
        </div>
        <div class="form-group">
          <label class="form-check">
            <input type="checkbox" name="is_featured" ${project?.is_featured ? "checked" : ""} />
            <span>Highlight as Featured Portfolio Project</span>
          </label>
        </div>
        <div class="flex gap-8 mt-16" style="justify-content:flex-end;">
          <button type="button" class="btn btn-secondary" id="projCancelBtn">Cancel</button>
          <button type="submit" class="btn btn-primary">${isEdit ? "Save Changes" : "Create Project"}</button>
        </div>
      </form>
    `,
    {
      maxWidth: "620px",
      onMount: (body) => {
        body.querySelector("#projCancelBtn").addEventListener("click", closeModal);
        body.querySelector("#projectForm").addEventListener("submit", async (e) => {
          e.preventDefault();
          const fd = new FormData(e.target);
          const payload = {
            name: String(fd.get("name") || "").trim(),
            description: String(fd.get("description") || "").trim() || null,
            tech_stack: String(fd.get("tech_stack") || "").trim(),
            status: String(fd.get("status")),
            start_date: String(fd.get("start_date") || "") || null,
            target_date: String(fd.get("target_date") || "") || null,
            github_url: String(fd.get("github_url") || "").trim() || null,
            live_url: String(fd.get("live_url") || "").trim() || null,
            notes: String(fd.get("notes") || "").trim() || null,
            is_featured: e.target.is_featured.checked,
          };
          try {
            if (isEdit) {
              await api.updateProject(project.id, payload);
              showToast("Project updated.");
            } else {
              await api.createProject(payload);
              showToast("Project added to portfolio tracker!");
            }
            closeModal();
            onSaved();
          } catch (err) {
            showToast(err.message, "error");
          }
        });
      },
    }
  );
}

export async function renderProjects(container, ctx) {
  const filter = ctx.state.projectFilter || "";
  const projects = await api.projects(filter);
  const allProjects = filter ? await api.projects("") : projects;

  const counts = {
    total: allProjects.length,
    planned: allProjects.filter((p) => p.status === "Planned").length,
    inProgress: allProjects.filter((p) => p.status === "In Progress").length,
    completed: allProjects.filter((p) => p.status === "Completed").length,
  };

  container.innerHTML = `
    <div class="view-enter">
      <div class="grid grid-4 mb-16">
        <div class="stat-card"><div class="stat-label">Total Projects</div><div class="stat-value">${counts.total}</div></div>
        <div class="stat-card"><div class="stat-label">Planned</div><div class="stat-value" style="color:#94a3b8;">${counts.planned}</div></div>
        <div class="stat-card"><div class="stat-label">In Progress</div><div class="stat-value" style="color:#fbbf24;">${counts.inProgress}</div></div>
        <div class="stat-card"><div class="stat-label">Completed</div><div class="stat-value accent-text">${counts.completed}</div></div>
      </div>

      <div class="card card-compact mb-16">
        <div class="flex flex-wrap justify-between items-center gap-12">
          <div class="tabs-row">
            <button class="tab-btn ${!filter ? "active" : ""}" data-proj-filter="">All</button>
            ${PROJECT_STATUSES.map(
              (s) => `<button class="tab-btn ${filter === s ? "active" : ""}" data-proj-filter="${s}">${s}</button>`
            ).join("")}
          </div>
          <button class="btn btn-primary btn-sm" id="newProjectBtn">+ Add Project</button>
        </div>
      </div>

      ${
        projects.length === 0
          ? `
        <div class="card">
          <div class="empty-state">
            <p style="font-size:15px;font-weight:700;color:var(--text-primary);">No projects yet</p>
            <p>Track your Python mini projects, FastAPI backends, React apps, and flagship full-stack portfolio builds here.</p>
            <button class="btn btn-primary btn-sm mt-12" id="emptyNewProjectBtn">+ Create Your First Project</button>
          </div>
        </div>`
          : `
        <div class="grid grid-3">
          ${projects
            .map((p) => {
              const tags = (p.tech_stack || "")
                .split(",")
                .map((s) => s.trim())
                .filter(Boolean);
              return `
            <div class="card project-card">
              <div>
                <div class="flex justify-between items-center gap-8 mb-12" style="margin-bottom:8px;">
                  ${statusBadge(p.status)}
                  ${p.is_featured ? `<span class="badge badge-amber">★ Featured</span>` : ""}
                </div>
                <h3 style="font-size:16px;font-weight:700;margin-bottom:6px;">${escapeHtml(p.name)}</h3>
                <p style="font-size:12.5px;color:var(--text-secondary);line-height:1.5;">${escapeHtml(p.description || "No description provided.")}</p>
                ${
                  tags.length
                    ? `<div class="flex flex-wrap gap-6 mt-12">${tags.map((t) => `<span class="tech-tag">${escapeHtml(t)}</span>`).join("")}</div>`
                    : ""
                }
              </div>
              <div>
                <div class="divider"></div>
                <div class="flex justify-between items-center gap-8" style="font-size:11.5px;color:var(--text-muted);margin-bottom:10px;">
                  <span>Start: ${p.start_date || "—"}</span>
                  <span>Target: ${p.target_date || "—"}</span>
                </div>
                <div class="flex justify-between items-center gap-8">
                  <div class="flex gap-8">
                    ${p.github_url ? `<a href="${escapeHtml(p.github_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-xs">GitHub</a>` : ""}
                    ${p.live_url ? `<a href="${escapeHtml(p.live_url)}" target="_blank" rel="noopener noreferrer" class="btn btn-secondary btn-xs">Live Demo</a>` : ""}
                  </div>
                  <div class="flex gap-6">
                    <button class="icon-btn" data-edit-proj="${p.id}" title="Edit"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg></button>
                    <button class="icon-btn danger" data-del-proj="${p.id}" title="Delete"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/></svg></button>
                  </div>
                </div>
              </div>
            </div>`;
            })
            .join("")}
        </div>`
      }
    </div>
  `;

  container.querySelectorAll("[data-proj-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      ctx.state.projectFilter = btn.getAttribute("data-proj-filter");
      ctx.reload();
    });
  });
  container.querySelector("#newProjectBtn")?.addEventListener("click", () => openProjectModal(null, () => ctx.reload()));
  container.querySelector("#emptyNewProjectBtn")?.addEventListener("click", () => openProjectModal(null, () => ctx.reload()));
  container.querySelectorAll("[data-edit-proj]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = projects.find((x) => x.id === Number(btn.getAttribute("data-edit-proj")));
      if (p) openProjectModal(p, () => ctx.reload());
    });
  });
  container.querySelectorAll("[data-del-proj]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const ok = await confirmDialog("Delete Project", "Delete this project record permanently?");
      if (!ok) return;
      try {
        await api.deleteProject(btn.getAttribute("data-del-proj"));
        showToast("Project deleted.");
        ctx.reload();
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  });
}
