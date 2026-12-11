"use strict";

function selectPlotPoint(point) {
  const scope = point.closest(".telemetry-plot") || document;
  scope.querySelectorAll(".plot-point.is-selected").forEach((selected) => {
    selected.classList.remove("is-selected");
    selected.setAttribute("aria-pressed", "false");
  });
  point.classList.add("is-selected");
  point.setAttribute("aria-pressed", "true");

  const detail =
    scope.querySelector("[data-point-detail]") ||
    document.querySelector("[data-point-detail]");
  if (!detail) return;

  const empty = detail.querySelector(".point-detail-empty");
  const list = detail.querySelector("dl");
  if (empty) empty.hidden = true;
  if (list) list.hidden = false;

  detail.querySelector("[data-detail-value]").textContent =
    `${point.dataset.value} V`;
  detail.querySelector("[data-detail-time]").textContent =
    `${point.dataset.time} s`;
  detail.querySelector("[data-detail-row]").textContent =
    point.dataset.row;
}

function selectYamcsPoint(point) {
  const scope = point.closest(".telemetry-plot") || document;
  scope.querySelectorAll(".yamcs-point.is-selected").forEach((selected) => {
    selected.classList.remove("is-selected");
    selected.setAttribute("aria-pressed", "false");
  });
  point.classList.add("is-selected");
  point.setAttribute("aria-pressed", "true");

  const detail = scope.querySelector("[data-yamcs-point-detail]");
  if (!detail) return;

  const empty = detail.querySelector(".point-detail-empty");
  const list = detail.querySelector("dl");
  if (empty) empty.hidden = true;
  if (list) list.hidden = false;

  detail.querySelector("[data-yamcs-detail-value]").textContent =
    `${point.dataset.value} ${point.dataset.unit}`;
  detail.querySelector("[data-yamcs-detail-utc]").textContent =
    `${point.dataset.utc} (+${point.dataset.time}s)`;
  detail.querySelector("[data-yamcs-detail-raw]").textContent =
    String(point.dataset.raw);
  detail.querySelector("[data-yamcs-detail-status]").textContent =
    point.dataset.status;
}

document.querySelectorAll(".plot-point").forEach((point) => {
  point.addEventListener("click", () => selectPlotPoint(point));
  point.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      selectPlotPoint(point);
    }
  });
});

document.querySelectorAll(".yamcs-point").forEach((point) => {
  point.addEventListener("click", () => selectYamcsPoint(point));
  point.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      selectYamcsPoint(point);
    }
  });
});

document.querySelectorAll("[data-source-select]").forEach((select) => {
  select.addEventListener("change", () => {
    const form = select.closest("form");
    if (form) form.submit();
  });
});

(function initYamcsWorkspace() {
  const replayForm = document.querySelector("[data-yamcs-replay-form]");
  const paramSelect = document.querySelector("[data-yamcs-param]");
  const windowSelect = document.querySelector("[data-yamcs-window]");
  const customDateFields = document.querySelectorAll("[data-custom-date]");
  const exactDateInputs = document.querySelectorAll("[data-exact-date]");
  const paramHidden = document.querySelector("[data-harness-param-hidden]");

  function syncCustomDates() {
    if (!windowSelect || !replayForm) return;
    const mode = windowSelect.value;
    const isCustom = mode === "custom";
    const keepExact = mode === "saved" || mode === "last_session";
    replayForm.classList.toggle("has-custom-dates", isCustom);
    customDateFields.forEach((label) => {
      label.hidden = !isCustom;
      const input = label.querySelector("input");
      if (input) {
        input.disabled = !isCustom;
        input.required = isCustom;
      }
    });
    exactDateInputs.forEach((input) => {
      input.disabled = !keepExact;
    });
  }

  if (windowSelect && replayForm) {
    windowSelect.addEventListener("change", () => {
      syncCustomDates();
      if (windowSelect.value !== "custom") {
        replayForm.submit();
      }
    });
  }

  if (paramSelect && replayForm) {
    paramSelect.addEventListener("change", () => {
      if (paramHidden) paramHidden.value = paramSelect.value;
      if (!windowSelect || windowSelect.value !== "custom") {
        replayForm.submit();
      }
    });
  }

  const harnessForm = document.querySelector("[data-yamcs-harness]");
  if (!harnessForm) return;

  const badge = harnessForm.querySelector("[data-harness-state]");
  const stateLabel = harnessForm.querySelector("[data-harness-state-label]");
  const startBtn = harnessForm.querySelector("[data-harness-start]");
  const stopBtn = harnessForm.querySelector("[data-harness-stop]");
  const modeSel = harnessForm.querySelector("[data-harness-mode]");
  const intervalInput = harnessForm.querySelector("[data-harness-interval]");
  const countEl = harnessForm.querySelector("[data-harness-count]");
  const startUtcEl = harnessForm.querySelector("[data-harness-start-utc]");
  const lastEl = harnessForm.querySelector("[data-harness-last]");

  let pollTimer = null;

  function applyStatus(state) {
    const running = Boolean(state.running);
    if (badge) badge.classList.toggle("is-running", running);
    if (stateLabel) stateLabel.textContent = running ? "Sending" : "Idle";
    if (startBtn) startBtn.disabled = running;
    if (stopBtn) stopBtn.disabled = !running;
    if (countEl) countEl.textContent = String(state.packets_sent ?? 0);
    if (startUtcEl) startUtcEl.textContent = state.started_at || "—";
    if (lastEl) {
      lastEl.textContent = state.error
        ? `Error: ${state.error}`
        : (state.last_frame || "—");
    }

    if (running && !pollTimer) {
      pollTimer = window.setInterval(pollStatus, 1000);
    } else if (!running && pollTimer) {
      window.clearInterval(pollTimer);
      pollTimer = null;
    }
  }

  async function pollStatus() {
    try {
      const res = await fetch("/api/yamcs/harness/status");
      if (res.ok) applyStatus(await res.json());
    } catch (_) {
      // Ignore transient poll errors
    }
  }

  if (startBtn) {
    startBtn.addEventListener("click", async (event) => {
      event.preventDefault();
      startBtn.disabled = true;
      startBtn.setAttribute("aria-busy", "true");
      try {
        const res = await fetch("/api/yamcs/harness/start", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode: modeSel ? modeSel.value : "golden",
            interval: intervalInput ? Number(intervalInput.value || 1.0) : 1.0,
          }),
        });
        if (res.ok) {
          applyStatus(await res.json());
        } else {
          const err = await res.json().catch(() => ({}));
          if (lastEl) lastEl.textContent = `Error: ${err.detail || res.statusText}`;
          startBtn.disabled = false;
        }
      } catch (err) {
        if (lastEl) lastEl.textContent = `Error: ${err}`;
        startBtn.disabled = false;
      } finally {
        startBtn.removeAttribute("aria-busy");
      }
    });
  }

  if (stopBtn) {
    stopBtn.addEventListener("click", async (event) => {
      event.preventDefault();
      stopBtn.disabled = true;
      stopBtn.setAttribute("aria-busy", "true");
      try {
        const res = await fetch("/api/yamcs/harness/stop", { method: "POST" });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          if (lastEl) lastEl.textContent = `Error: ${err.detail || res.statusText}`;
          stopBtn.disabled = false;
          return;
        }
        const state = await res.json();
        applyStatus(state);
        if (state.started_at && state.stopped_at) {
          const url = new URL("/runs", window.location.origin);
          url.searchParams.set("source", "yamcs");
          url.searchParams.set("yamcs_window", "last_session");
          url.searchParams.set(
            "yamcs_parameter",
            paramSelect ? paramSelect.value : "/AVION/EPS/BatteryVoltage"
          );
          url.searchParams.set("yamcs_start", state.started_at);
          url.searchParams.set("yamcs_stop", state.stopped_at);
          window.location.assign(url.toString());
        }
      } catch (_) {
        stopBtn.disabled = false;
      } finally {
        stopBtn.removeAttribute("aria-busy");
      }
    });
  }

  pollStatus();
})();
