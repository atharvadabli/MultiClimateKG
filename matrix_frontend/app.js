const state = { data: null, search: '' };
const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#039;');

async function init() {
  state.data = await (await fetch('comparison_data.json')).json();
  document.getElementById('runMeta').innerHTML = `Run <strong>${esc(state.data.run_id || 'pending')}</strong><br>${esc(state.data.region_id || '')}`;
  document.getElementById('searchInput').addEventListener('input', event => { state.search = event.target.value.trim().toLowerCase(); render(); });
  render();
}

function render() {
  const total = state.data.query_count || 0;
  const matches = state.data.matrix_matches || 0;
  document.getElementById('summary').innerHTML = [["Expected-outcome matches", `${matches}/${total}`, matches === total ? 'good' : 'warn'], ["Queries completed", `${state.data.completed || 0}/${total}`, ''], ["Evaluation status", matches === total ? 'All rows match' : 'Review needed', matches === total ? 'good' : 'warn']].map(item => `<div class="summary-card ${item[2]}"><span>${esc(item[0])}</span><strong>${esc(item[1])}</strong></div>`).join('');
  const queries = (state.data.queries || []).filter(query => !state.search || [query.query_id, query.run_query_id, query.query, query.expected_behavior, query.answer, query.target_climate_variable].join(' ').toLowerCase().includes(state.search));
  document.getElementById('categoryTabs').innerHTML = queries.map((query, index) => `<a href="#${esc(query.run_query_id)}"><span>${String(index + 1).padStart(2, '0')}</span>${esc(query.run_query_id)}</a>`).join('');
  document.getElementById('comparisonRoot').innerHTML = queries.length ? queries.map(card).join('') : '<div class="empty">No rows match this search.</div>';
}

function card(query) {
  const evaluation = query.evaluation || {};
  const matched = evaluation.matrix_match === true;
  const score = evaluation.total == null ? '—' : `${evaluation.total}/12`;
  const scores = Object.entries(evaluation.scores || {}).map(([key, value]) => `<span><b>${esc(key.replaceAll('_', ' '))}</b><em>${esc(value)}/2</em></span>`).join('');
  const warnings = (evaluation.warnings || []).map(item => `<li>${esc(item)}</li>`).join('');
  return `<article id="${esc(query.run_query_id)}" class="card"><div class="card-head"><div><h2>${esc(query.run_query_id)}</h2><p>${esc(query.query_id)} · ${esc(query.target_climate_variable)}</p></div><strong class="pill ${matched ? 'pass' : 'fail'}">${matched ? 'MATCH' : 'REVIEW'} · ${esc(score)}</strong></div><div class="outcome ${matched ? 'pass' : 'fail'}"><span>${matched ? '✓ Expected outcome matched' : '! Expected outcome needs review'}</span><span>Observed: <b>${esc(evaluation.observed || 'not evaluated')}</b></span><span>Expected: <b>${esc(evaluation.expected_label || '—')}</b></span></div><div class="block"><h3>Question</h3><p>${esc(query.query)}</p></div><div class="block expected"><h3>Expected outcome</h3><p>${esc(query.expected_behavior)}</p></div><div class="scores">${scores}</div><div class="response ${query.answer ? '' : 'missing'}"><h3>Generated response</h3><p>${esc(query.answer || 'No saved response.')}</p></div>${warnings ? `<details><summary>Pipeline warnings (${(evaluation.warnings || []).length})</summary><ul>${warnings}</ul></details>` : ''}<div class="links">${query.answer_path ? `<a href="${esc(query.answer_path)}">answer.md</a>` : ''}${query.query_report_path ? `<a href="${esc(query.query_report_path)}">query_report.json</a>` : ''}</div></article>`;
}

init().catch(error => { document.getElementById('comparisonRoot').innerHTML = `<div class="empty">Failed to load data: ${esc(error.message)}</div>`; });
