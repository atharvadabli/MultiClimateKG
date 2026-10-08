const state = {
  data: null,
  category: null,
  variant: 'with_data',
  search: '',
  scores: JSON.parse(localStorage.getItem('climatekgEvalScores') || '{}'),
};

const categoryHelp = {
  'Evidence Retrieval': 'Checks whether the response retrieves directly supported findings and values with provenance.',
  'Contextual Reasoning': 'Checks whether area characteristics affect the mechanism chain or transferability.',
  'Boundary Handling': 'Checks whether unsupported exact values or missing data are handled cautiously.',
  'Spatial / Decision Support': 'Checks whether recommendations preserve spatial uncertainty and tradeoffs.',
};

async function init() {
  const response = await fetch('comparison_data.json');
  state.data = await response.json();
  state.category = state.data.categories[0];
  document.getElementById('runMeta').innerHTML = `Run <strong>${state.data.run_id}</strong><br>${state.data.complete}/${state.data.total} complete, ${state.data.errors} errors`;
  document.getElementById('variantSelect').addEventListener('change', event => {
    state.variant = event.target.value;
    render();
  });
  document.getElementById('searchInput').addEventListener('input', event => {
    state.search = event.target.value.trim().toLowerCase();
    render();
  });
  document.getElementById('resetScores').addEventListener('click', () => {
    if (!confirm('Reset all saved scores and notes?')) return;
    state.scores = {};
    localStorage.removeItem('climatekgEvalScores');
    render();
  });
  render();
}

function saveScores() {
  localStorage.setItem('climatekgEvalScores', JSON.stringify(state.scores));
}

function render() {
  renderTabs();
  renderWinnerBoard();
  renderComparison();
}

function renderTabs() {
  const root = document.getElementById('categoryTabs');
  root.innerHTML = '';
  for (const category of state.data.categories) {
    const button = document.createElement('button');
    button.className = `tab ${category === state.category ? 'active' : ''}`;
    button.innerHTML = `<span>${category}</span><span>${countForCategory(category)}</span>`;
    button.onclick = () => {
      state.category = category;
      render();
    };
    root.appendChild(button);
  }
}

function countForCategory(category) {
  const pair = state.data.category_pairs.find(item => item.category === category);
  return pair ? pair.regions.length : 0;
}

function renderWinnerBoard() {
  const root = document.getElementById('winnerBoard');
  const totals = { B: 0, C: 0, ties: 0 };
  for (const category of state.data.categories) {
    const winner = categoryWinner(category);
    if (winner === 'B') totals.B += 1;
    else if (winner === 'C') totals.C += 1;
    else totals.ties += 1;
  }
  root.innerHTML = `
    <div class="winner-item"><span>Semi-arid KG</span><strong>${totals.B}</strong></div>
    <div class="winner-item"><span>Humid-subtropical KG</span><strong>${totals.C}</strong></div>
    <div class="winner-item"><span>Tie / undecided</span><strong>${totals.ties}</strong></div>
  `;
}

function categoryWinner(category) {
  const pair = state.data.category_pairs.find(item => item.category === category);
  if (!pair) return 'tie';
  const totals = pair.regions.map(region => ({ code: region.code, total: totalForQuery(region.query.base_query_id) }));
  const [a, b] = totals;
  if (!a || !b || a.total === b.total) return 'tie';
  return a.total > b.total ? a.code : b.code;
}

function renderComparison() {
  const root = document.getElementById('comparisonRoot');
  const pair = state.data.category_pairs.find(item => item.category === state.category);
  if (!pair) {
    root.innerHTML = '<div class="panel">No category selected.</div>';
    return;
  }
  root.innerHTML = '';
  const section = document.createElement('section');
  section.className = 'category-section';
  section.appendChild(categoryHeader(pair));
  section.appendChild(verificationExplainer());
  const grid = document.createElement('div');
  grid.className = 'region-grid';
  for (const region of pair.regions) {
    if (matchesSearch(region.query)) grid.appendChild(regionCard(region));
  }
  section.appendChild(grid);
  section.appendChild(pairComparisonPanel(pair));
  section.appendChild(decisionPanel(pair));
  root.appendChild(section);
}

function verificationExplainer() {
  const el = document.createElement('details');
  el.className = 'verification-explainer';
  const verified = state.data.auto_evaluation_explanation?.what_is_verified || [];
  const notVerified = state.data.auto_evaluation_explanation?.what_is_not_verified_automatically || [];
  el.innerHTML = `
    <summary>How grounding is verified</summary>
    <div class="explain-grid">
      <div><h3>Automatic checks</h3><ul>${verified.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul></div>
      <div><h3>Still needs human judgment</h3><ul>${notVerified.map(x => `<li>${escapeHtml(x)}</li>`).join('')}</ul></div>
    </div>
  `;
  return el;
}

function categoryHeader(pair) {
  const el = document.createElement('div');
  el.className = 'category-header';
  const winner = categoryWinner(pair.category);
  const winnerText = winner === 'B' ? 'Semi-arid KG currently leads' : winner === 'C' ? 'Humid-subtropical KG currently leads' : 'Tie or not scored yet';
  el.innerHTML = `<div><h2>${pair.category}</h2><p>${categoryHelp[pair.category] || ''}</p></div><span class="badge">${winnerText}</span>`;
  return el;
}

function matchesSearch(query) {
  if (!state.search) return true;
  const text = JSON.stringify(query).toLowerCase();
  return text.includes(state.search);
}

function regionCard(region) {
  const query = region.query;
  const el = document.createElement('article');
  el.className = 'region-card';
  el.innerHTML = `
    <div class="region-title">
      <div><h3>${region.label}</h3><p class="muted">${query.base_query_id}</p></div>
      <span class="badge">${region.code}</span>
    </div>
    <div class="card-body"></div>
    <div class="score-panel"></div>
  `;
  const body = el.querySelector('.card-body');
  if (state.variant === 'both') {
    body.appendChild(variantBlock('With Data', query.variants.with_data));
    body.appendChild(variantBlock('Without Data', query.variants.without_data));
  } else {
    body.appendChild(variantBlock(state.variant === 'with_data' ? 'With Data' : 'Without Data', query.variants[state.variant]));
  }
  el.querySelector('.score-panel').appendChild(scorePanel(query.base_query_id, region.code));
  return el;
}

function variantBlock(label, variant) {
  const wrap = document.createElement('div');
  wrap.className = 'variant-stack';
  const answer = variant.answer || 'No answer text found.';
  wrap.innerHTML = `
    <div class="variant-label">${label} · ${variant.short_query_id}</div>
    <div class="question">${escapeHtml(variant.question)}</div>
    <div class="metrics">${metricHtml(variant.metrics)}</div>
    ${groundingSummary(variant.auto_evaluation)}
    ${warningHtml(variant.metrics.warnings)}
    <div class="answer ${answer.startsWith('Retrieved evidence could not support') ? 'empty' : ''}">${formatAnswer(answer)}</div>
    ${groundingDetails(variant.auto_evaluation)}
  `;
  return wrap;
}

function groundingSummary(evaluation = {}) {
  const score = evaluation.grounding_score ?? 0;
  const label = evaluation.grounding_label || 'unknown';
  return `<div class="grounding ${label}"><strong>Answer verification</strong><span>${score}/100 · ${label}</span></div>`;
}

function groundingDetails(evaluation = {}) {
  const checks = evaluation.checks || [];
  if (!checks.length) return '';
  return `<details class="check-details"><summary>Trace checks</summary><div class="check-list">${checks.map(check => `
    <div class="check ${check.passed ? 'pass' : 'fail'}">
      <span>${check.passed ? 'PASS' : 'FAIL'}</span>
      <strong>${escapeHtml(check.name)}</strong>
      <em>${escapeHtml(check.detail)}</em>
    </div>`).join('')}</div></details>`;
}

function metricHtml(metrics) {
  const rows = [
    ['mode', metrics.mode || 'n/a'],
    ['facets', metrics.context_facets],
    ['claims', metrics.claim_candidates],
    ['paths', metrics.paths],
    ['blocks', metrics.source_blocks],
    ['grounded', metrics.grounded_items],
  ];
  if (metrics.top_context_score !== null && metrics.top_context_score !== undefined) rows.splice(2, 0, ['ctx', metrics.top_context_score.toFixed(2)]);
  return rows.map(([k, v]) => `<span class="metric"><strong>${k}</strong><em>${v}</em></span>`).join('');
}

function warningHtml(warnings) {
  if (!warnings || !warnings.length) return '';
  return `<div class="warning-list">Warnings: ${warnings.map(escapeHtml).join(', ')}</div>`;
}

function scorePanel(baseId, regionCode) {
  const key = `${baseId}:${regionCode}`;
  if (!state.scores[key]) state.scores[key] = { values: {}, notes: '' };
  const record = state.scores[key];
  for (const item of state.data.rubric) {
    if (record.values[item.id] === undefined) record.values[item.id] = 0;
  }
  const panel = document.createElement('div');
  for (const item of state.data.rubric) {
    const row = document.createElement('div');
    row.className = 'score-row';
    row.innerHTML = `<label title="${escapeHtml(item.help)}">${item.label}</label><input type="range" min="0" max="2" step="1" value="${record.values[item.id]}"><strong>${record.values[item.id]}</strong>`;
    const input = row.querySelector('input');
    const value = row.querySelector('strong');
    input.oninput = () => {
      record.values[item.id] = Number(input.value);
      value.textContent = input.value;
      saveScores();
      renderWinnerBoard();
      updateTotal(panel, key);
    };
    panel.appendChild(row);
  }
  const total = document.createElement('div');
  total.className = 'score-total';
  total.innerHTML = `<span>Human score</span><strong data-total>${totalForKey(key)} / 14</strong>`;
  panel.appendChild(total);
  return panel;
}

function updateTotal(panel, key) {
  panel.querySelector('[data-total]').textContent = `${totalForKey(key)} / 14`;
}

function totalForQuery(baseId) {
  return totalForKey(`${baseId}:B`) + totalForKey(`${baseId}:C`);
}

function totalForKey(key) {
  const record = state.scores[key];
  if (!record) return 0;
  return Object.values(record.values || {}).reduce((sum, value) => sum + Number(value || 0), 0);
}

function pairComparisonPanel(pair) {
  const el = document.createElement('div');
  el.className = 'pair-panel';
  el.innerHTML = '<h2>With-data vs without-data comparison</h2>';
  const grid = document.createElement('div');
  grid.className = 'pair-grid';
  for (const region of pair.regions) {
    const ev = region.query.pair_evaluation || {};
    const card = document.createElement('div');
    card.className = 'pair-card';
    card.innerHTML = `
      <h3>${region.label}</h3>
      <div class="winner-item"><span>With-data grounding</span><strong>${ev.with_data_grounding_score ?? 0}</strong></div>
      <div class="winner-item"><span>Without-data grounding</span><strong>${ev.without_data_grounding_score ?? 0}</strong></div>
      <div class="winner-item"><span>Grounding delta</span><strong>${ev.grounding_delta_with_minus_without ?? 0}</strong></div>
      <div class="winner-item"><span>Claim delta</span><strong>${ev.claim_delta_with_minus_without ?? 0}</strong></div>
      <p class="muted">${escapeHtml(ev.interpretation || '')}</p>
    `;
    grid.appendChild(card);
  }
  el.appendChild(grid);
  return el;
}

function decisionPanel(pair) {
  const key = `decision:${pair.category}`;
  if (!state.scores[key]) state.scores[key] = { winner: 'undecided', notes: '' };
  const record = state.scores[key];
  const el = document.createElement('div');
  el.className = 'compare-decision';
  el.innerHTML = `
    <label>Comparison notes<textarea placeholder="Why did one KG answer better for this category?">${escapeHtml(record.notes || '')}</textarea></label>
    <label>Manual winner<select>
      <option value="undecided">Undecided</option>
      <option value="B">Semi-arid KG</option>
      <option value="C">Humid-subtropical KG</option>
      <option value="tie">Tie</option>
    </select></label>
  `;
  const select = el.querySelector('select');
  select.value = record.winner || 'undecided';
  select.onchange = () => {
    record.winner = select.value;
    saveScores();
  };
  el.querySelector('textarea').oninput = event => {
    record.notes = event.target.value;
    saveScores();
  };
  return el;
}

function formatAnswer(text) {
  return escapeHtml(text).replace(/\[([^\]]+)\]/g, '<span class="citation">[$1]</span>');
}

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"]/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[char]));
}

init().catch(error => {
  document.body.innerHTML = `<pre>Failed to load dashboard: ${escapeHtml(error.stack || error.message)}</pre>`;
});

