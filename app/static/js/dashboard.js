// Upload chart on the dashboard. Data comes from data attributes on the canvas,
// so the template doesn't need inline JavaScript.
(() => {
  const canvas = document.getElementById("activityChart");
  if (!canvas || typeof Chart === "undefined") {
    return;
  }
  const labels = JSON.parse(canvas.dataset.labels);
  const data = JSON.parse(canvas.dataset.uploads);

  new Chart(canvas, {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          data,
          backgroundColor: "#1765d1",
          borderRadius: 4,
          borderSkipped: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: true,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, ticks: { stepSize: 1, precision: 0 } },
      },
    },
  });
})();
