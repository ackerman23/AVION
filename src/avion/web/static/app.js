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
