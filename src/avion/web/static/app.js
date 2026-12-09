"use strict";

function selectPlotPoint(point) {
  document.querySelectorAll(".plot-point.is-selected").forEach((selected) => {
    selected.classList.remove("is-selected");
  });
  point.classList.add("is-selected");

  const detail = document.querySelector("[data-point-detail]");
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

document.querySelectorAll(".plot-point").forEach((point) => {
  point.addEventListener("click", () => selectPlotPoint(point));
  point.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      selectPlotPoint(point);
    }
  });
});

(function initYamcsControls() {
  const harnessEl = document.querySelector("[data-yamcs-harness]");
  const replayForm = document.querySelector("[data-yamcs-replay-form]");
  const startInput = document.querySelector("[data-yamcs-start]");
  const stopInput = document.querySelector("[data-yamcs-stop]");

  let pollTimer = null;

  function applyHarnessStatus(state) {
    if (!harnessEl) return;
    const badge = harnessEl.querySelector("[data-harness-state]");
    const startBtn = harnessEl.querySelector("[data-harness-start]");
    const stopBtn = harnessEl.querySelector("[data-harness-stop]");
    const countEl = harnessEl.querySelector("[data-harness-count]");
    const startUtcEl = harnessEl.querySelector("[data-harness-start-utc]");
    const lastEl = harnessEl.querySelector("[data-harness-last]");

    if (badge) badge.textContent = state.running ? "Running" : "Stopped";
    if (startBtn) startBtn.disabled = Boolean(state.running);
    if (stopBtn) stopBtn.disabled = !state.running;
    if (countEl) countEl.textContent = String(state.packets_sent ?? 0);
    if (startUtcEl) startUtcEl.textContent = state.started_at || "—";
    if (lastEl) lastEl.textContent = state.error ? `Error: ${state.error}` : (state.last_frame || "—");

    if (startInput && state.started_at) {
      startInput.value = state.started_at;
    }
    if (stopInput) {
      const endTs = state.stopped_at || state.last_packet_at;
      if (endTs) {
        // Add 2s margin so the final packet falls inside [start, stop)
        const buffered = new Date(Date.parse(endTs) + 2000).toISOString();
        stopInput.value = buffered;
      }
    }

    if (state.running && !pollTimer) {
      pollTimer = window.setInterval(pollHarness, 1500);
    } else if (!state.running && pollTimer) {
      window.clearInterval(pollTimer);
      pollTimer = null;
    }
  }

  async function pollHarness() {
    try {
      const res = await fetch("/api/yamcs/harness/status");
      if (res.ok) applyHarnessStatus(await res.json());
    } catch (_) {
      // Ignore transient poll errors
    }
  }

  if (harnessEl) {
    const startBtn = harnessEl.querySelector("[data-harness-start]");
    const stopBtn = harnessEl.querySelector("[data-harness-stop]");
    const modeSel = harnessEl.querySelector("[data-harness-mode]");
    const intervalInput = harnessEl.querySelector("[data-harness-interval]");

    if (startBtn) {
      startBtn.addEventListener("click", async () => {
        startBtn.disabled = true;
        const res = await fetch("/api/yamcs/harness/start", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode: modeSel ? modeSel.value : "golden",
            interval: intervalInput ? Number(intervalInput.value || 1.0) : 1.0,
          }),
        });
        if (res.ok) {
          applyHarnessStatus(await res.json());
        } else {
          startBtn.disabled = false;
        }
      });
    }

    if (stopBtn) {
      stopBtn.addEventListener("click", async () => {
        stopBtn.disabled = true;
        const res = await fetch("/api/yamcs/harness/stop", { method: "POST" });
        if (res.ok) {
          applyHarnessStatus(await res.json());
        }
      });
    }

    pollHarness();
  }

  if (replayForm) {
    const outputEl = document.querySelector("[data-yamcs-output]");
    replayForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const checked = Array.from(
        replayForm.querySelectorAll('input[name="parameters"]:checked')
      ).map((el) => el.value);
      const mdbInput = replayForm.querySelector("[data-yamcs-mdb]");
      const submitBtn = replayForm.querySelector("[data-yamcs-submit]");

      if (submitBtn) submitBtn.disabled = true;
      if (outputEl) {
        outputEl.hidden = false;
        outputEl.innerHTML = "<p>Running read-only Yamcs archive replay…</p>";
      }

      try {
        const res = await fetch("/api/yamcs/replay", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            parameters: checked,
            start: startInput ? startInput.value.trim() : "",
            stop: stopInput ? stopInput.value.trim() : "",
            mdb_revision: mdbInput ? mdbInput.value.trim() : "xtce-1.0",
          }),
        });
        const data = await res.json();
        if (!outputEl) return;
        if (data.status === "ok" && data.manifest) {
          const m = data.manifest;
          const qualities = Object.entries(m.quality_counts || {})
            .map(([k, v]) => `${k}: ${v}`)
            .join(", ");
          const refs = (m.evidence_refs || [])
            .slice(0, 8)
            .map((r) => `<li><code>${r}</code></li>`)
            .join("");
          outputEl.innerHTML = `
            <div class="replay-summary">
              <dl>
                <div><dt>Run ID</dt><dd><code>${m.run_id}</code></dd></div>
                <div><dt>Observations</dt><dd>${m.observation_count}</dd></div>
                <div><dt>Limit violations</dt><dd>${m.limit_violation_count}</dd></div>
                <div><dt>Quality</dt><dd>${qualities || "—"}</dd></div>
                <div><dt>Yamcs version</dt><dd>${(m.access && m.access.yamcs_version) || "—"}</dd></div>
              </dl>
            </div>
            <p class="section-label">Evidence references (first 8 of ${(m.evidence_refs || []).length})</p>
            <ul class="evidence-list">${refs}</ul>
          `;
        } else {
          outputEl.innerHTML = `
            <div class="empty-inline" role="alert">
              <h3>Yamcs replay ${data.status || "failed"}</h3>
              <p>${data.reason || "Check that Yamcs is running and packets exist in this window."}</p>
            </div>
          `;
        }
      } catch (err) {
        if (outputEl) {
          outputEl.innerHTML = `<div class="empty-inline" role="alert"><h3>Request failed</h3><p>${err}</p></div>`;
        }
      } finally {
        if (submitBtn) submitBtn.disabled = false;
      }
    });
  }
})();
