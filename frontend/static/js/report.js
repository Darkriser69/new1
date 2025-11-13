// Report Generation & Visualization (Chart.js)
(function () {
  const $ = (id) => document.getElementById(id);
  let artifactChart = null;
  let filePieChart = null;

  function destroyCharts() {
    if (artifactChart) { artifactChart.destroy(); artifactChart = null; }
    if (filePieChart) { filePieChart.destroy(); filePieChart = null; }
  }

  function renderArtifactBar(artifactSummary) {
    const labels = Object.keys(artifactSummary || {});
    const data = Object.values(artifactSummary || {});
    const ctx = $("artifactBar").getContext('2d');
    artifactChart = new Chart(ctx, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Artifacts',
          data,
          backgroundColor: '#7cb8ff',
          borderRadius: 8,
        }]
      },
      options: {
        responsive: true,
        plugins: { legend: { display: false } },
        scales: {
          x: { grid: { display: false } },
          y: { grid: { color: 'rgba(148,163,184,0.2)' }, beginAtZero: true }
        }
      }
    });
  }

  function renderFilePie(fileCounts) {
    const labels = ['Normal', 'Hidden', 'Deleted', 'Recovered'];
    const data = [fileCounts.normal||0, fileCounts.hidden||0, fileCounts.deleted||0, fileCounts.recovered||0];
    const colors = ['#a5d8ff', '#c7f0d8', '#f7c77d', '#f5a3a3'];
    const ctx = $("filePie").getContext('2d');
    filePieChart = new Chart(ctx, {
      type: 'pie',
      data: {
        labels,
        datasets: [{ data, backgroundColor: colors }]
      },
      options: {
        responsive: true,
        plugins: { legend: { position: 'bottom' } }
      }
    });
  }

  function renderSummary(report) {
    const s = report.summary || {};
    const tl = report.timeline || {};
    const html = `
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon"><i class="fas fa-database"></i></div>
          <div class="stat-content"><h3>${s.total_files_analyzed||0}</h3><p>Total files analyzed</p></div>
        </div>
        <div class="stat-card">
          <div class="stat-icon"><i class="fas fa-trash-alt"></i></div>
          <div class="stat-content"><h3>${s.deleted_files_count||0}</h3><p>Deleted files</p></div>
        </div>
        <div class="stat-card">
          <div class="stat-icon"><i class="fas fa-exclamation-triangle"></i></div>
          <div class="stat-content"><h3>${s.suspicious_files_count||0}</h3><p>Suspicious files</p></div>
        </div>
        <div class="stat-card">
          <div class="stat-icon"><i class="fas fa-bug"></i></div>
          <div class="stat-content"><h3>${s.anomalies_count||0}</h3><p>Anomalies detected</p></div>
        </div>
      </div>
      <div class="info-grid">
        <div class="info-item"><div class="info-label">Case ID</div><div class="info-value">${report.case_id}</div></div>
        <div class="info-item"><div class="info-label">Generated</div><div class="info-value">${new Date(report.timestamp).toLocaleString()}</div></div>
        <div class="info-item"><div class="info-label">Timeline First</div><div class="info-value">${tl.first || 'N/A'}</div></div>
        <div class="info-item"><div class="info-label">Timeline Last</div><div class="info-value">${tl.last || 'N/A'}</div></div>
      </div>
    `;
    $("reportSummary").innerHTML = html;
  }

  function renderTimelineOverview(report) {
    const tl = report.timeline || {};
    $("timelineOverview").innerHTML = `
      <p class="text-muted">Entries: <strong>${tl.count||0}</strong></p>
      <p class="text-muted">First: <strong>${tl.first || 'N/A'}</strong></p>
      <p class="text-muted">Last: <strong>${tl.last || 'N/A'}</strong></p>
    `;
  }

  function renderAnomalies(report) {
    const anomalies = report.anomalies || [];
    if (!anomalies.length) {
      $("anomaliesList").innerHTML = '<div class="text-muted">No anomalies detected.</div>';
      return;
    }
    const list = anomalies.slice(0, 100).map(a => `<div class="file-item"><div class="file-name">${a}</div></div>`).join('');
    $("anomaliesList").innerHTML = list;
  }

  async function fetchReport(caseId) {
    const res = await fetch(`/api/cases/${caseId}/report`);
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Failed to fetch report');
    return data.report;
  }

  function openReport(caseId) {
    const modal = $("reportModal");
    const closeBtn = $("reportModalClose");
    const downloadBtn = $("downloadPdfBtn");

    destroyCharts();
    $("reportModalTitle").textContent = `Case Report ? ${caseId}`;
    $("reportSummary").innerHTML = '<div class="text-muted">Loading report...</div>';
    $("timelineOverview").innerHTML = '';
    $("anomaliesList").innerHTML = '';

    modal.classList.add('active');

    fetchReport(caseId)
      .then((report) => {
        renderSummary(report);
        renderArtifactBar(report.artifact_summary || {});
        renderFilePie(report.file_counts || {});
        renderTimelineOverview(report);
        renderAnomalies(report);
        downloadBtn.onclick = () => {
          window.location.href = `/api/cases/${caseId}/report/download`;
        };
      })
      .catch((err) => {
        $("reportSummary").innerHTML = `<div class="text-danger">${err.message}</div>`;
      });

    function close() { modal.classList.remove('active'); destroyCharts(); }
    closeBtn.onclick = close;
    modal.addEventListener('click', (e) => { if (e.target.id === 'reportModal') close(); });
  }

  // Expose to global
  window.openReportModal = openReport;
})();
