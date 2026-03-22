/* ── AI Resume Analyzer — Frontend Logic ──────────────────────────────────── */

// Use relative URL so it always matches whatever host/port the server is on
const API_BASE = '';

// ── DOM refs ──────────────────────────────────────────────────────────────────
const dropZone    = document.getElementById('drop-zone');
const fileInput   = document.getElementById('file-input');
const fileInfo    = document.getElementById('file-info');
const fileName    = document.getElementById('file-name');
const fileSize    = document.getElementById('file-size');
const removeFile  = document.getElementById('remove-file');
const jobDesc     = document.getElementById('job-desc');
const charCount   = document.getElementById('char-count');
const analyzeBtn  = document.getElementById('analyze-btn');
const errorBanner = document.getElementById('error-banner');
const errorMsg    = document.getElementById('error-msg');
const loader      = document.getElementById('loader');
const results     = document.getElementById('results');
const downloadBtn = document.getElementById('download-btn');

let selectedFile  = null;
let skillChartInst = null;
let rolesChartInst = null;
let lastResult     = null;

// ── Character counter ─────────────────────────────────────────────────────────
function updateCharCount() {
  charCount.textContent = jobDesc.value.length;
}
jobDesc.addEventListener('input', updateCharCount);
updateCharCount();

// ── File handling ─────────────────────────────────────────────────────────────
function setFile(file) {
  if (!file) return;
  const ext = file.name.split('.').pop().toLowerCase();
  if (!['pdf', 'docx'].includes(ext)) {
    showError('Only PDF and DOCX files are supported.');
    return;
  }
  selectedFile = file;
  fileName.textContent = file.name;
  fileSize.textContent = `(${(file.size / 1024).toFixed(1)} KB)`;
  fileInfo.classList.remove('hidden');
  dropZone.classList.add('hidden');
  hideError();
}

function clearFile() {
  selectedFile = null;
  fileInput.value = '';
  fileInfo.classList.add('hidden');
  dropZone.classList.remove('hidden');
}

fileInput.addEventListener('change', () => setFile(fileInput.files[0]));
removeFile.addEventListener('click', clearFile);

// Drag & drop
dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('drag-over'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag-over'));
dropZone.addEventListener('drop', e => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  setFile(e.dataTransfer.files[0]);
});

// ── Error helpers ─────────────────────────────────────────────────────────────
function showError(msg) {
  errorMsg.textContent = msg;
  errorBanner.classList.remove('hidden');
}
function hideError() {
  errorBanner.classList.add('hidden');
}

// ── Score color ───────────────────────────────────────────────────────────────
function scoreColor(score) {
  if (score >= 75) return '#34d399';
  if (score >= 50) return '#fbbf24';
  if (score >= 25) return '#fb923c';
  return '#f87171';
}

function confidenceStyle(label) {
  const map = {
    'Excellent Match': { bg: 'rgba(52,211,153,0.15)',  border: '#34d399', color: '#34d399' },
    'Good Match':      { bg: 'rgba(96,165,250,0.15)',  border: '#60a5fa', color: '#60a5fa' },
    'Moderate Match':  { bg: 'rgba(251,191,36,0.15)',  border: '#fbbf24', color: '#fbbf24' },
    'Weak Match':      { bg: 'rgba(251,146,60,0.15)',  border: '#fb923c', color: '#fb923c' },
    'Poor Match':      { bg: 'rgba(248,113,113,0.15)', border: '#f87171', color: '#f87171' },
  };
  return map[label] || map['Poor Match'];
}

// ── Ring chart (doughnut) ─────────────────────────────────────────────────────
function drawRing(canvasId, score) {
  const ctx = document.getElementById(canvasId).getContext('2d');
  const color = scoreColor(score);
  return new Chart(ctx, {
    type: 'doughnut',
    data: {
      datasets: [{
        data: [score, 100 - score],
        backgroundColor: [color, 'rgba(255,255,255,0.06)'],
        borderWidth: 0,
        borderRadius: 6,
      }]
    },
    options: {
      cutout: '72%',
      plugins: { legend: { display: false }, tooltip: { enabled: false } },
      animation: { duration: 900, easing: 'easeOutQuart' },
    }
  });
}

// ── Skill bar chart ───────────────────────────────────────────────────────────
function drawSkillChart(matched, missing) {
  if (skillChartInst) { skillChartInst.destroy(); }
  const labels = [...matched, ...missing];
  if (!labels.length) { document.getElementById('chart-card').classList.add('hidden'); return; }
  document.getElementById('chart-card').classList.remove('hidden');

  const colors = [
    ...matched.map(() => 'rgba(52,211,153,0.75)'),
    ...missing.map(() => 'rgba(248,113,113,0.75)'),
  ];
  const ctx = document.getElementById('skill-chart').getContext('2d');
  skillChartInst = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        data: labels.map(() => 1),
        backgroundColor: colors,
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      indexAxis: 'x',
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => matched.includes(ctx.label) ? 'Matched' : 'Missing'
          }
        }
      },
      scales: {
        y: { display: false },
        x: {
          ticks: { color: 'rgba(255,255,255,0.65)', font: { size: 11 }, maxRotation: 40 },
          grid: { color: 'rgba(255,255,255,0.05)' },
        }
      },
      animation: { duration: 700 },
    }
  });
}

// ── Roles horizontal bar chart ────────────────────────────────────────────────
function drawRolesChart(roles) {
  if (rolesChartInst) { rolesChartInst.destroy(); }
  if (!roles.length) { document.getElementById('roles-chart-wrap').innerHTML = '<p style="color:var(--muted);font-size:.85rem">No role suggestions available.</p>'; return; }

  const labels = roles.map(r => r.role);
  const scores = roles.map(r => r.score);
  const colors = scores.map(s => scoreColor(s));

  const ctx = document.getElementById('roles-chart').getContext('2d');
  rolesChartInst = new Chart(ctx, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        data: scores,
        backgroundColor: colors,
        borderRadius: 6,
        borderSkipped: false,
      }]
    },
    options: {
      indexAxis: 'y',
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: ctx => `${ctx.raw}% match` } }
      },
      scales: {
        x: {
          max: 110,
          ticks: { color: 'rgba(255,255,255,0.55)', callback: v => v + '%' },
          grid: { color: 'rgba(255,255,255,0.05)' },
        },
        y: {
          ticks: { color: 'rgba(255,255,255,0.75)', font: { size: 12 } },
          grid: { display: false },
        }
      },
      animation: { duration: 700 },
    }
  });
}

// ── Render badges ─────────────────────────────────────────────────────────────
function renderBadges(containerId, skills, cls) {
  const el = document.getElementById(containerId);
  if (!skills.length) {
    el.innerHTML = '<span class="badge-none">None detected</span>';
    return;
  }
  el.innerHTML = skills.map(s => `<span class="badge ${cls}">${s}</span>`).join('');
}

// ── Render candidate info ─────────────────────────────────────────────────────
function renderCandidateInfo(data) {
  document.getElementById('candidate-info').innerHTML = `
    <div class="info-row"><span class="info-key">Name</span><span>${data.name}</span></div>
    <div class="info-row"><span class="info-key">Email</span><span>${data.email}</span></div>
    <div class="info-row"><span class="info-key">Phone</span><span>${data.phone}</span></div>
  `;

  const projBlock = document.getElementById('projects-block');
  const projList  = document.getElementById('projects-list');
  if (data.projects && data.projects.length) {
    projList.innerHTML = data.projects.slice(0, 6).map(p => `<li>${p}</li>`).join('');
    projBlock.classList.remove('hidden');
  } else {
    projBlock.classList.add('hidden');
  }
}

// ── Render scores ─────────────────────────────────────────────────────────────
function renderScores(data) {
  const semantic = data.semantic_score;
  const skill    = data.skill_score;
  const overall  = Math.round(semantic * 0.6 + skill * 0.4);

  // Destroy previous ring charts if any
  Chart.getChart('semantic-ring')?.destroy();
  Chart.getChart('skill-ring')?.destroy();

  drawRing('semantic-ring', semantic);
  drawRing('skill-ring', skill);

  document.getElementById('semantic-val').textContent = semantic + '%';
  document.getElementById('skill-val').textContent    = skill + '%';
  document.getElementById('overall-score').textContent = overall + '%';

  const chip  = document.getElementById('confidence-chip');
  const style = confidenceStyle(data.confidence_label);
  chip.textContent = data.confidence_label;
  chip.style.background   = style.bg;
  chip.style.border       = `1px solid ${style.border}`;
  chip.style.color        = style.color;
}

// ── PDF download ──────────────────────────────────────────────────────────────
downloadBtn.addEventListener('click', () => {
  if (!lastResult) return;
  generatePDFReport(lastResult);
});

function generatePDFReport(data) {
  // Build a printable HTML page and trigger browser print-to-PDF
  const overall = Math.round(data.semantic_score * 0.6 + data.skill_score * 0.4);

  const html = `<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8"/>
<title>Resume Analysis Report</title>
<style>
  body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; color: #1a1a2e; }
  h1 { color: #5b21b6; border-bottom: 3px solid #5b21b6; padding-bottom: 8px; }
  h2 { color: #1d4ed8; margin-top: 24px; font-size: 1rem; }
  .scores { display: flex; gap: 32px; margin: 16px 0; }
  .score-box { text-align: center; padding: 16px 24px; border-radius: 10px; background: #f3f4f6; }
  .score-num { font-size: 2rem; font-weight: 800; color: #5b21b6; }
  .score-lbl { font-size: 0.8rem; color: #6b7280; }
  .chip { display: inline-block; padding: 4px 14px; border-radius: 20px; background: #ede9fe; color: #5b21b6; font-size: 0.85rem; font-weight: 600; }
  .badges { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 8px; }
  .badge { padding: 3px 10px; border-radius: 14px; font-size: 0.78rem; }
  .b-skill   { background: #dbeafe; color: #1d4ed8; }
  .b-matched { background: #d1fae5; color: #065f46; }
  .b-missing { background: #fee2e2; color: #991b1b; }
  pre { background: #f9fafb; border-left: 4px solid #5b21b6; padding: 12px; font-family: Arial; font-size: 0.85rem; white-space: pre-wrap; }
  table { width: 100%; border-collapse: collapse; margin-top: 8px; }
  td { padding: 6px 10px; border-bottom: 1px solid #e5e7eb; font-size: 0.88rem; }
  td:first-child { color: #6b7280; width: 120px; }
</style>
</head>
<body>
<h1>AI Resume Analyzer Report</h1>

<h2>Candidate Information</h2>
<table>
  <tr><td>Name</td><td>${data.name}</td></tr>
  <tr><td>Email</td><td>${data.email}</td></tr>
  <tr><td>Phone</td><td>${data.phone}</td></tr>
</table>

<h2>Match Scores</h2>
<div class="scores">
  <div class="score-box"><div class="score-num">${data.semantic_score}%</div><div class="score-lbl">Semantic Match</div></div>
  <div class="score-box"><div class="score-num">${data.skill_score}%</div><div class="score-lbl">Skill Overlap</div></div>
  <div class="score-box"><div class="score-num">${overall}%</div><div class="score-lbl">Overall Score</div></div>
</div>
<span class="chip">${data.confidence_label}</span>

<h2>Resume Skills</h2>
<div class="badges">${data.resume_skills.map(s => `<span class="badge b-skill">${s}</span>`).join('') || 'None'}</div>

<h2>Matched Skills</h2>
<div class="badges">${data.matched_skills.map(s => `<span class="badge b-matched">${s}</span>`).join('') || 'None'}</div>

<h2>Missing Skills</h2>
<div class="badges">${data.missing_skills.map(s => `<span class="badge b-missing">${s}</span>`).join('') || 'None'}</div>

${data.projects && data.projects.length ? `<h2>Projects</h2><ul>${data.projects.map(p => `<li>${p}</li>`).join('')}</ul>` : ''}

<h2>Improvement Suggestions</h2>
<pre>${data.suggestions}</pre>

<h2>Suggested Job Roles</h2>
<table>
  ${data.suggested_roles.map(r => `<tr><td>${r.role}</td><td>${r.score}% match</td></tr>`).join('')}
</table>
</body>
</html>`;

  const win = window.open('', '_blank');
  win.document.write(html);
  win.document.close();
  win.focus();
  setTimeout(() => win.print(), 600);
}

// ── Main analyze ──────────────────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
  hideError();

  if (!selectedFile) { showError('Please upload a resume file (PDF or DOCX).'); return; }
  if (!jobDesc.value.trim()) { showError('Please enter a job description.'); return; }

  // Show loader, hide results
  loader.classList.remove('hidden');
  results.classList.add('hidden');
  analyzeBtn.disabled = true;

  const formData = new FormData();
  formData.append('file', selectedFile);
  formData.append('job_description', jobDesc.value.trim());

  try {
    const res = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      body: formData,
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(err.detail || `Server error ${res.status}`);
    }

    const data = await res.json();
    lastResult = data;

    // ── Render everything ──
    renderScores(data);
    renderCandidateInfo(data);
    renderBadges('resume-skills',  data.resume_skills,  'badge-skill');
    renderBadges('matched-skills', data.matched_skills, 'badge-matched');
    renderBadges('missing-skills', data.missing_skills, 'badge-missing');
    drawSkillChart(data.matched_skills, data.missing_skills);
    drawRolesChart(data.suggested_roles);
    document.getElementById('suggestions').textContent = data.suggestions;

    results.classList.remove('hidden');
    results.scrollIntoView({ behavior: 'smooth', block: 'start' });

  } catch (err) {
    showError(err.message || 'Failed to connect to the API. Make sure the backend is running.');
  } finally {
    loader.classList.add('hidden');
    analyzeBtn.disabled = false;
  }
});
