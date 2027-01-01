/**
 * UDAAN 2027 — Chart.js Dark Theme Helpers
 */

const activeCharts = new Map();

export function destroyAllCharts() {
  activeCharts.forEach((chart) => {
    try {
      chart.destroy();
    } catch (_) {}
  });
  activeCharts.clear();
}

export function renderChart(canvasId, config) {
  if (typeof window.Chart === "undefined") {
    const canvas = document.getElementById(canvasId);
    if (canvas && canvas.parentElement) {
      canvas.parentElement.innerHTML =
        `<div class="empty-state" style="padding:28px;"><p>Chart.js failed to load (offline mode). Data tables remain available.</p></div>`;
    }
    return null;
  }

  const canvas = document.getElementById(canvasId);
  if (!canvas) return null;

  if (activeCharts.has(canvasId)) {
    activeCharts.get(canvasId).destroy();
    activeCharts.delete(canvasId);
  }

  window.Chart.defaults.color = "#94a3b8";
  window.Chart.defaults.font.family = "'Inter', -apple-system, sans-serif";
  window.Chart.defaults.font.size = 11.5;

  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        labels: {
          color: "#cbd5e1",
          boxWidth: 11,
          usePointStyle: true,
          padding: 14,
        },
      },
      tooltip: {
        backgroundColor: "#0f172a",
        borderColor: "rgba(16, 185, 129, 0.35)",
        borderWidth: 1,
        titleColor: "#f8fafc",
        bodyColor: "#cbd5e1",
        padding: 10,
        cornerRadius: 8,
      },
    },
  };

  const merged = {
    ...config,
    options: deepMerge(baseOptions, config.options || {}),
  };

  const chart = new window.Chart(canvas.getContext("2d"), merged);
  activeCharts.set(canvasId, chart);
  return chart;
}

function deepMerge(target, source) {
  const out = { ...target };
  for (const key of Object.keys(source)) {
    if (
      source[key] &&
      typeof source[key] === "object" &&
      !Array.isArray(source[key]) &&
      target[key] &&
      typeof target[key] === "object"
    ) {
      out[key] = deepMerge(target[key], source[key]);
    } else {
      out[key] = source[key];
    }
  }
  return out;
}

export const defaultScales = {
  x: {
    grid: { color: "rgba(255,255,255,0.04)", drawBorder: false },
    ticks: { color: "#64748b" },
  },
  y: {
    beginAtZero: true,
    grid: { color: "rgba(255,255,255,0.05)", drawBorder: false },
    ticks: { color: "#64748b" },
  },
};
