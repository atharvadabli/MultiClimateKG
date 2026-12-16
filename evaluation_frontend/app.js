const state = {
  data: null,
  search: '',
};

async function init() {
  const response = await fetch('comparison_data.json');
  state.data = await response.json();
  document.getElementById('runMeta').innerHTML = `Matrix <strong>${escapeHtml(state.data.run_id || 'pending')}</strong><br>${escapeHtml(state.data.note || '')}`;
  const variantSelect = document.getElementById('variantSelect');
  if (variantSelect) variantSelect.style.display = 'none';
  const resetScores = document.getElementById('resetScores');
  if (resetScores) resetScores.style.display = 'none';
  document.getElementById('searchInput').addEventListener('input', event => {
    state.search = event.target.value.trim().toLowerCase();
    render();
  });
  render();
}

function render() {
  renderRows();
  renderMatrix();
}

function renderRows() {
  const root = document.getElementById('categoryTabs');
  root.innerHTML = '';
  for (const [index, row] of (state.data.matrix_rows || []).entries()) {
    const button = document.createElement('button');
    button.className = 'tab active';
    button.innerHTML = `<span>Row ${index + 1}</span><span>${escapeHtml(row)}</span>`;
    root.appendChild(button);
  }
}

function renderMatrix() {
  const root = document.getElementById('comparisonRoot');
  const regions = state.data.regions || [];
  if (!regions.length) {
    root.innerHTML = `
      <section class="category-section">
        <div class="category-header">
          <div>
            <h2>New Test Matrix</h2>
            <p>Only the latest complete-data / incomplete-data matrix is kept here. Run the new queries to populate response comparisons.</p>
          </div>
          <span class="badge">No old responses loaded</span>
        </div>
        <div class="panel">
          <h3>Matrix Rows</h3>
          <ol>${(state.data.matrix_rows || []).map(row => `<li>${escapeHtml(row)}</li>`).join('')}</ol>
        </div>
      </section>
    `;
    return;
  }
  root.innerHTML = regions.map(region => regionSection(region)).join('');
}

function regionSection(region) {
  const queries = (region.queries || []).filter(query => matchesSearch(query));
  return `
    <section class="category-section">
      <div class="category-header">
        <div><h2>${escapeHtml(region.label || region.region_id)}</h2><p>${escapeHtml(region.region_id || '')}</p></div>
      </div>
      <div class="region-grid">${queries.map(queryCard).join('')}</div>
    </section>
  `;
}

function queryCard(query) {
  const responses = Array.isArray(query.responses) ? query.responses : [];
  const answer = query.answer || responses.find(response => response && (response.text || response.answer))?.text || responses.find(response => response && response.answer)?.answer || '';
  const responseMarkup = answer
    ? `<div class="answer"><strong>Response</strong><p>${escapeHtml(answer)}</p>${responses.map(response => response?.path || response?.answer_path).filter(Boolean).map(path => `<code>${escapeHtml(path)}</code>`).join('')}</div>`
    : `<div class="answer missing"><strong>Response</strong><p>No saved response is available for this matrix query.</p></div>`;
  return `
    <article class="region-card">
      <div class="card-head">
        <div><h3>${escapeHtml(query.query_id)}</h3><p>${escapeHtml(query.data_condition)} · ${escapeHtml(query.watershed_case)}</p></div>
        <span class="score-pill">${escapeHtml(query.tests)}</span>
      </div>
      <div class="question-block"><strong>Query</strong><p>${escapeHtml(query.query)}</p></div>
      <div class="question-block"><strong>Expected behavior</strong><p>${escapeHtml(query.expected_behavior)}</p></div>
      ${responseMarkup}
    </article>
  `;
}

function matchesSearch(query) {
  if (!state.search) return true;
  const haystack = [query.query_id, query.data_condition, query.watershed_case, query.tests, query.query, query.expected_behavior].join(' ').toLowerCase();
  return haystack.includes(state.search);
}

function escapeHtml(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

init().catch(error => {
  document.getElementById('comparisonRoot').innerHTML = `<div class="panel">Failed to load matrix data: ${escapeHtml(error.message)}</div>`;
});
