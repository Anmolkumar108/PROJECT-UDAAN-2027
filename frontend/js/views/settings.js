import { api } from "../api.js";
import {
  escapeHtml,
  formatBytes,
  formatDateTimeIst,
  showToast,
} from "../utils.js";

export async function renderSettings(container, ctx) {
  const bundle = await api.settings();
  const map = bundle.settings_map || {};
  const db = bundle.database_info || {};
  const backups = bundle.backups || [];

  container.innerHTML = `
    <div class="view-enter">
      <div class="grid grid-asymmetric">
        <!-- Profile & Goals Settings -->
        <form id="settingsForm" class="card">
          <div class="card-header">
            <div>
              <h3 class="card-title">Personal Preferences & Goals</h3>
              <p class="card-subtitle">All settings persist safely in your local SQLite database.</p>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Save Settings</button>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Owner Display Name</label>
              <input class="form-control" name="owner_name" value="${escapeHtml(map.owner_name || "Developer")}" />
            </div>
            <div class="form-group">
              <label class="form-label">Daily Study Target (Hours)</label>
              <input type="number" step="0.5" min="0.5" max="16" class="form-control mono" name="daily_study_target_hours" value="${escapeHtml(map.daily_study_target_hours || "6.0")}" />
            </div>
          </div>
          <div class="form-group">
            <label class="form-label">Application Tagline</label>
            <input class="form-control" name="tagline" value="${escapeHtml(map.tagline || "365 Days. One Mission. One Transformation.")}" />
          </div>
          <div class="form-group">
            <label class="form-label">Mission Statement</label>
            <textarea class="form-control" name="mission_statement">${escapeHtml(map.mission_statement || "")}</textarea>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label class="form-label">Morning Planning Reminder (IST)</label>
              <input type="time" class="form-control mono" name="reminder_time" value="${escapeHtml(map.reminder_time || "09:00")}" />
            </div>
            <div class="form-group">
              <label class="form-label">Evening Review Reminder (IST)</label>
              <input type="time" class="form-control mono" name="evening_review_time" value="${escapeHtml(map.evening_review_time || "21:30")}" />
            </div>
          </div>
          <div class="form-group">
            <label class="form-check">
              <input type="checkbox" name="reminder_enabled" ${map.reminder_enabled === "true" ? "checked" : ""} />
              <span>Enable browser notification reminders (requires browser permission)</span>
            </label>
          </div>
          <div class="flex gap-8">
            <button type="button" class="btn btn-secondary btn-sm" id="requestNotifBtn">Request Notification Permission</button>
          </div>
        </form>

        <!-- Data Safety, Backups & Maintenance -->
        <div class="flex flex-col gap-16">
          <div class="card">
            <div class="card-header">
              <div>
                <h3 class="card-title">Database & Data Safety</h3>
                <p class="card-subtitle">Local-first storage — your data never leaves your computer.</p>
              </div>
            </div>
            <div class="grid grid-2 mb-16">
              <div class="card card-compact" style="background:var(--bg-surface-2);">
                <div style="font-size:11px;color:var(--text-muted);">DATABASE FILE</div>
                <div class="mono" style="font-size:13px;font-weight:700;margin-top:4px;">${escapeHtml(db.database_file || "udaan_2027.db")}</div>
                <div style="font-size:11.5px;color:var(--text-secondary);">${db.size_kb || 0} KB</div>
              </div>
              <div class="card card-compact" style="background:var(--bg-surface-2);">
                <div style="font-size:11px;color:var(--text-muted);">TIMEZONE</div>
                <div class="mono" style="font-size:13px;font-weight:700;margin-top:4px;">${escapeHtml(db.timezone || "Asia/Kolkata")}</div>
                <div style="font-size:11.5px;color:var(--text-secondary);">Last backup: ${bundle.last_backup_at ? escapeHtml(formatDateTimeIst(bundle.last_backup_at)) : "None yet"}</div>
              </div>
            </div>

            <div class="flex flex-wrap gap-8">
              <button class="btn btn-primary btn-sm" id="createBackupBtn">Create SQLite Backup</button>
              <button class="btn btn-secondary btn-sm" id="exportJsonBtn">Export Full JSON</button>
              <button class="btn btn-secondary btn-sm" id="reseedMissingBtn">Verify 365 Days</button>
            </div>
          </div>

          <!-- Backups List -->
          <div class="card">
            <div class="card-header">
              <h3 class="card-title">Saved Backups (${backups.length})</h3>
            </div>
            ${
              backups.length === 0
                ? `<p style="font-size:12.5px;color:var(--text-muted);">No backups created yet. Click "Create SQLite Backup" to snapshot your progress.</p>`
                : `
              <div class="activity-list">
                ${backups
                  .map(
                    (b) => `
                  <div class="activity-item" style="align-items:center;">
                    <div class="activity-dot"></div>
                    <div style="flex:1;min-width:0;">
                      <div class="mono" style="font-size:12px;font-weight:600;word-break:break-all;">${escapeHtml(b.filename)}</div>
                      <div style="font-size:11px;color:var(--text-muted);">${escapeHtml(b.backup_type)} · ${formatBytes(b.size_bytes)} · ${escapeHtml(formatDateTimeIst(b.created_at))}</div>
                    </div>
                    <a href="/api/settings/backups/${encodeURIComponent(b.filename)}" class="btn btn-ghost btn-xs">Download</a>
                  </div>`
                  )
                  .join("")}
              </div>`
            }
          </div>
        </div>
      </div>
    </div>
  `;

  container.querySelector("#settingsForm")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const fd = new FormData(e.target);
    try {
      await api.updateSettings({
        owner_name: String(fd.get("owner_name") || "Developer").trim(),
        daily_study_target_hours: String(fd.get("daily_study_target_hours") || "6.0"),
        tagline: String(fd.get("tagline") || "").trim(),
        mission_statement: String(fd.get("mission_statement") || "").trim(),
        reminder_time: String(fd.get("reminder_time") || "09:00"),
        evening_review_time: String(fd.get("evening_review_time") || "21:30"),
        reminder_enabled: e.target.reminder_enabled.checked ? "true" : "false",
      });
      showToast("Settings saved.");
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  container.querySelector("#requestNotifBtn")?.addEventListener("click", async () => {
    if (!("Notification" in window)) {
      showToast("Browser notifications are not supported here.", "info");
      return;
    }
    const perm = await Notification.requestPermission();
    showToast(`Notification permission: ${perm}`, perm === "granted" ? "success" : "info");
  });

  container.querySelector("#createBackupBtn")?.addEventListener("click", async () => {
    try {
      const res = await api.createBackup();
      showToast(res.message);
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  container.querySelector("#exportJsonBtn")?.addEventListener("click", async () => {
    try {
      const res = await api.exportJson();
      showToast(res.message);
      ctx.reload();
    } catch (err) {
      showToast(err.message, "error");
    }
  });

  container.querySelector("#reseedMissingBtn")?.addEventListener("click", async () => {
    try {
      const res = await api.reseedMissing();
      showToast(`${res.message} (${res.stats.daily_plans} daily plans verified.)`);
    } catch (err) {
      showToast(err.message, "error");
    }
  });
}
