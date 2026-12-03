document.addEventListener("DOMContentLoaded", () => {
  const dataTag = document.getElementById("dashboardChartData");
  if (!dataTag || typeof Chart === "undefined") return;

  const payload = JSON.parse(dataTag.textContent);

  const revCanvas = document.getElementById("revenueChart");
  if (revCanvas) {
    new Chart(revCanvas, {
      type: "bar",
      data: {
        labels: payload.labels,
        datasets: [
          {
            label: "Faturamento (R$)",
            data: payload.faturamento,
            backgroundColor: "rgba(220, 38, 38, 0.78)",
            borderColor: "#ef4444",
            borderWidth: 1,
            borderRadius: 8,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: "#9CA3AF" }, grid: { display: false } },
          y: {
            beginAtZero: true,
            ticks: { color: "#9CA3AF", callback: (v) => `R$ ${v}` },
            grid: { color: "rgba(255,255,255,0.06)" },
          },
        },
      },
    });
  }

  const srvCanvas = document.getElementById("servicesChart");
  if (srvCanvas) {
    new Chart(srvCanvas, {
      type: "doughnut",
      data: {
        labels: payload.servicosLabels.length ? payload.servicosLabels : ["Sem dados"],
        datasets: [
          {
            data: payload.servicosQtd.length ? payload.servicosQtd : [1],
            backgroundColor: ["#DC2626", "#F8FAFC", "#22C55E", "#F59E0B", "#6366F1"],
            borderWidth: 0,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: "bottom",
            labels: { color: "#D1D5DB", boxWidth: 12, font: { size: 11 } },
          },
        },
      },
    });
  }
});
