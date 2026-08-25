/**
 * ReconAI — Cutting through the mismatch
 * Quiet, Minimalist & Premium Fintech Controller
 */

// State Management
let reconData = null;
let currentTab = 'matched';
let currentSearchQuery = '';

// DOM Initialization
document.addEventListener('DOMContentLoaded', () => {
  initAmbientMeshCanvas();
  checkInitialStatus();
});

// Ambient Generative Particle Canvas (Marco-style organic aura)
function initAmbientMeshCanvas() {
  const canvas = document.getElementById('ambientCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let width, height;
  let particles = [];

  function resize() {
    width = canvas.width = window.innerWidth;
    height = canvas.height = window.innerHeight;
  }
  window.addEventListener('resize', resize);
  resize();

  // Create subtle floating particles in an organic cluster
  const numParticles = 45;
  for (let i = 0; i < numParticles; i++) {
    particles.push({
      x: width * 0.5 + (Math.random() - 0.5) * 450,
      y: height * 0.35 + (Math.random() - 0.5) * 350,
      baseX: width * 0.5 + (Math.random() - 0.5) * 450,
      baseY: height * 0.35 + (Math.random() - 0.5) * 350,
      radius: Math.random() * 1.8 + 0.6,
      angle: Math.random() * Math.PI * 2,
      speed: 0.003 + Math.random() * 0.004,
      range: 20 + Math.random() * 40,
      alpha: 0.15 + Math.random() * 0.35
    });
  }

  function draw() {
    ctx.clearRect(0, 0, width, height);

    // Draw connecting mesh lines
    for (let i = 0; i < particles.length; i++) {
      for (let j = i + 1; j < particles.length; j++) {
        const dx = particles[i].x - particles[j].x;
        const dy = particles[i].y - particles[j].y;
        const dist = Math.sqrt(dx * dx + dy * dy);

        if (dist < 110) {
          ctx.beginPath();
          ctx.moveTo(particles[i].x, particles[i].y);
          ctx.lineTo(particles[j].x, particles[j].y);
          const lineAlpha = (1 - dist / 110) * 0.12;
          ctx.strokeStyle = `rgba(46, 229, 157, ${lineAlpha})`;
          ctx.lineWidth = 0.8;
          ctx.stroke();
        }
      }
    }

    // Draw particles
    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.angle += p.speed;
      p.x = p.baseX + Math.cos(p.angle) * p.range;
      p.y = p.baseY + Math.sin(p.angle * 1.2) * p.range;

      ctx.beginPath();
      ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
      ctx.fillStyle = `rgba(46, 229, 157, ${p.alpha})`;
      ctx.fill();
    }

    requestAnimationFrame(draw);
  }

  draw();
}

// Initial status check & auto-run
async function checkInitialStatus() {
  try {
    const res = await fetch('/api/status');
    const data = await res.json();
    if (data.status === 'ok') {
      const statusText = document.getElementById('navStatusText');
      if (statusText) statusText.textContent = `${data.orders_count} Orders Loaded`;
      await runReconciliation(false);
    }
  } catch (err) {
    console.warn('Initial check failed:', err);
  }
}

// Run Reconciliation
async function runReconciliation(showToastNotification = true) {
  const btn = document.getElementById('btnHeroReconcile');
  const btnText = document.getElementById('btnText');
  if (btn) btn.classList.add('loading');
  if (btnText) btnText.textContent = 'Processing Funnel...';

  const statusText = document.getElementById('navStatusText');
  if (statusText) statusText.textContent = 'Matching...';

  try {
    const response = await fetch('/api/reconcile', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' }
    });

    const data = await response.json();
    if (data.status === 'error') {
      throw new Error(data.message || 'Reconciliation error');
    }

    reconData = data;
    renderCleanDashboard(data);

    if (showToastNotification) {
      showToast(`Matched ${data.matched_orders} of ${data.total_orders} orders (${data.match_rate}%)`, 'success');
    }

    if (statusText) statusText.textContent = 'All Systems Synchronized';
  } catch (err) {
    console.error('Reconciliation error:', err);
    showToast(`Error: ${err.message}`, 'error');
    if (statusText) statusText.textContent = 'Engine Offline';
  } finally {
    if (btn) btn.classList.remove('loading');
    if (btnText) btnText.textContent = 'Run Reconciliation ↗';
  }
}

// Regenerate Synthetic Data
async function generateDataset() {
  const btn = document.getElementById('btnGenData');
  if (btn) {
    btn.disabled = true;
    btn.style.opacity = '0.6';
  }

  try {
    const response = await fetch('/api/generate-data', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ seed: Math.floor(Math.random() * 10000) })
    });

    const result = await response.json();
    if (result.status === 'success') {
      showToast(result.message, 'success');
      await runReconciliation(true);
    } else {
      throw new Error(result.message || 'Failed to generate dataset');
    }
  } catch (err) {
    console.error('Data generation failed:', err);
    showToast(`Error: ${err.message}`, 'error');
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.style.opacity = '1';
    }
  }
}

// Render Dashboard Data
function renderCleanDashboard(data) {
  // 1. Hero Match Rate
  animateFloat('valMatchRate', 0, data.match_rate, 800, '%');

  // 2. Plain Language Sentences
  const summaryText = `${data.matched_orders} of ${data.total_orders} orders resolved automatically`;
  const summaryEl = document.getElementById('heroSummarySentence');
  if (summaryEl) summaryEl.textContent = summaryText;

  const l1 = data.layer_counts?.L1_exact || 0;
  const l2 = data.layer_counts?.L2_fuzzy || 0;
  const l3 = data.layer_counts?.L3_llm || 0;
  let howStr = `${l1} exact matches, ${l2} close matches`;
  if (l3 > 0) howStr += `, ${l3} AI verified`;
  const howTextEl = document.getElementById('howText');
  if (howTextEl) howTextEl.textContent = howStr;

  // 3. Metric Banner Cards
  const valMatched = document.getElementById('valMatchedCount');
  if (valMatched) valMatched.innerHTML = `${data.matched_orders} <span class="metric-sub-inline">Matched</span>`;

  const valExc = document.getElementById('valExceptionCount');
  if (valExc) valExc.innerHTML = `${data.total_exceptions} <span class="metric-sub-inline">Flagged</span>`;

  const subExceptions = document.getElementById('subExceptions');
  if (subExceptions) {
    subExceptions.textContent = `${data.unmatched_orders_count} unpaid orders, ${data.unmatched_bank_count} stray/dup bank`;
  }

  // 4. Tab Badges
  const bMatch = document.getElementById('badgeMatchedCount');
  if (bMatch) bMatch.textContent = data.matched_orders;
  const bExc = document.getElementById('badgeExceptionsCount');
  if (bExc) bExc.textContent = data.total_exceptions;

  // 5. Render Ledger Table
  renderLedgerTable();
}

// Render Ledger Table Rows
function renderLedgerTable() {
  if (!reconData) return;

  const tbody = document.getElementById('reconTableBody');
  if (!tbody) return;

  const matched = reconData.matched || [];
  const exceptions = reconData.exceptions || [];

  let rows = [];

  if (currentTab === 'matched') {
    rows = matched.map(m => ({
      type: 'matched',
      orderId: m.order_id,
      subRef: m.txn_id ? `Txn: ${m.txn_id}` : '',
      amount: m.amount,
      statusLabel: m.layer === 'L1_exact' ? 'Matched (Exact)' : (m.layer === 'L2_fuzzy' ? 'Matched (Close)' : 'Matched (AI)'),
      statusClass: m.layer === 'L1_exact' ? 'matched-exact' : 'matched-close',
      why: m.reason || 'Exact match on amount, date and reference'
    }));
  } else if (currentTab === 'exceptions') {
    rows = exceptions.map(e => ({
      type: 'exception',
      orderId: e.id,
      subRef: e.side === 'order' ? 'Unmatched Order' : 'Bank Statement Record',
      amount: e.amount,
      statusLabel: 'Needs Review',
      statusClass: 'needs-review',
      why: e.reason || 'Unresolved record'
    }));
  } else {
    // All
    const mRows = matched.map(m => ({
      type: 'matched',
      orderId: m.order_id,
      subRef: m.txn_id ? `Txn: ${m.txn_id}` : '',
      amount: m.amount,
      statusLabel: m.layer === 'L1_exact' ? 'Matched (Exact)' : 'Matched (Close)',
      statusClass: m.layer === 'L1_exact' ? 'matched-exact' : 'matched-close',
      why: m.reason || 'Exact match'
    }));
    const eRows = exceptions.map(e => ({
      type: 'exception',
      orderId: e.id,
      subRef: e.side === 'order' ? 'Unmatched Order' : 'Bank Statement Record',
      amount: e.amount,
      statusLabel: 'Needs Review',
      statusClass: 'needs-review',
      why: e.reason || 'Needs Review'
    }));
    rows = [...mRows, ...eRows];
  }

  // Apply search query filter
  if (currentSearchQuery) {
    const q = currentSearchQuery.toLowerCase();
    rows = rows.filter(r => 
      (r.orderId && r.orderId.toLowerCase().includes(q)) ||
      (r.subRef && r.subRef.toLowerCase().includes(q)) ||
      (r.statusLabel && r.statusLabel.toLowerCase().includes(q)) ||
      (r.why && r.why.toLowerCase().includes(q)) ||
      (r.amount && String(r.amount).includes(q))
    );
  }

  if (rows.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="4">
          <div class="empty-state">
            <div class="empty-icon">⚲</div>
            <div class="empty-title">No records found</div>
            <div class="empty-desc">No transactions match your search filter.</div>
          </div>
        </td>
      </tr>`;
    return;
  }

  tbody.innerHTML = rows.map(r => {
    const formattedAmount = (r.amount !== undefined && r.amount !== null && !isNaN(r.amount))
      ? `₹${Number(r.amount).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
      : '₹--';

    const rowClass = r.type === 'matched' ? 'row-matched' : 'row-exception';

    return `
      <tr class="${rowClass}">
        <td>
          <div class="order-col-wrap">
            <span class="order-main-id">${escapeHtml(r.orderId)}</span>
            ${r.subRef ? `<span class="order-sub-ref">${escapeHtml(r.subRef)}</span>` : ''}
          </div>
        </td>
        <td>
          <span class="amount-val">${formattedAmount}</span>
        </td>
        <td>
          <span class="status-tag ${r.statusClass}">
            ${escapeHtml(r.statusLabel)}
          </span>
        </td>
        <td>
          <span class="why-val">${escapeHtml(r.why)}</span>
        </td>
      </tr>
    `;
  }).join('');
}

// Switch Table Tabs
function switchTableTab(tabName) {
  currentTab = tabName;

  const btnM = document.getElementById('tabBtnMatched');
  const btnE = document.getElementById('tabBtnExceptions');
  const btnA = document.getElementById('tabBtnAll');

  [btnM, btnE, btnA].forEach(b => b && b.classList.remove('active'));

  if (tabName === 'matched') {
    if (btnM) btnM.classList.add('active');
  } else if (tabName === 'exceptions') {
    if (btnE) btnE.classList.add('active');
  } else {
    if (btnA) btnA.classList.add('active');
  }

  renderLedgerTable();
}

// Search Filter Handler
function handleSearch(val) {
  currentSearchQuery = (val || '').trim();
  renderLedgerTable();
}

// Details Modal
function toggleDetailsModal() {
  const modal = document.getElementById('detailsModal');
  if (!modal) return;
  modal.style.display = modal.style.display === 'flex' ? 'none' : 'flex';
}

function handleModalOverlayClick(e) {
  if (e.target && e.target.id === 'detailsModal') {
    toggleDetailsModal();
  }
}

// Toast Notifications
function showToast(message, type = 'success') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.textContent = message;

  container.appendChild(toast);

  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(12px)';
    toast.style.transition = 'all 0.3s ease';
    setTimeout(() => toast.remove(), 300);
  }, 3500);
}

// Utility: Number animation
function animateFloat(id, start, end, duration, suffix = '') {
  const obj = document.getElementById(id);
  if (!obj || end === undefined || end === null) return;
  let startTimestamp = null;
  const step = (timestamp) => {
    if (!startTimestamp) startTimestamp = timestamp;
    const progress = Math.min((timestamp - startTimestamp) / duration, 1);
    const current = (progress * (end - start) + start).toFixed(1);
    obj.textContent = `${current}${suffix}`;
    if (progress < 1) {
      window.requestAnimationFrame(step);
    } else {
      obj.textContent = `${end}${suffix}`;
    }
  };
  window.requestAnimationFrame(step);
}

// Utility: HTML Escaping
function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}
