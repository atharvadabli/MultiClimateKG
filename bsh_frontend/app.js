const state = { data: null, search: '', filter: 'all' };
const esc = value => String(value ?? '').replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll("'", '&#039;');

async function init() {
  state.data = await (await fetch('data.json')).json();
  document.querySelector('#status').innerHTML = `<strong>${state.data.query_count}</strong> matrix queries<br><span>${state.data.responses_available}/${state.data.query_count} response pairs loaded</span>`;
  document.querySelector('#availability').textContent = `${state.data.responses_available} of ${state.data.query_count} query pairs have saved answer.md files. The remaining rows are shown with an explicit missing-artifact notice.`;
  document.querySelector('#search').oninput = event => { state.search = event.target.value.toLowerCase(); render(); };
  document.querySelector('#filter').onchange = event => { state.filter = event.target.value; render(); };
  render();
}

function category(query) {
  const tests = (query.tests || '').toLowerCase();
  if (tests.includes('retrieval')) return 'retrieval';
  if (tests.includes('reason')) return 'reasoning';
  if (tests.includes('boundary')) return 'boundary';
  return 'spatial';
}

function render() {
  const queries = state.data.queries.filter(query => {
    const matchesFilter = state.filter === 'all' || category(query) === state.filter;
    const text = [query.query_id, query.query, query.expected_behavior, query.tests, query.answer].join(' ').toLowerCase();
    return matchesFilter && (!state.search || text.includes(state.search));
  });
  document.querySelector('#nav').innerHTML = queries.map((query, index) => `<button class="nav-item" data-index="${index}"><span>${String(index + 1).padStart(2, '0')}</span>${esc(query.query_id)}</button>`).join('');
  document.querySelector('#cards').innerHTML = queries.length ? queries.map(card).join('') : '<div class="empty">No matrix rows match this search.</div>';
}

function responseBlock(query) {
  if (!query.responses || !query.responses.length) {
    return `<section class="response missing"><div><span class="response-label">Response file</span><h3>Not available locally</h3><p>No saved <code>answer.md</code> was found for this BSH matrix row. The query and expected behavior remain visible above.</p></div></section>`;
  }
  return `<section class="response loaded"><div><span class="response-label">Saved responses</span>${query.responses.map(response => {
    const answer = response.text || response.answer || query.answer || 'No response text was saved for this matrix row.';
    const path = response.path ?? response.answer_path ?? '';
    return `<div class="variant"><h3>${esc(response.label)}</h3><div class="answer-body">${esc(answer)}</div><code>${esc(path)}</code></div>`;
  }).join('')}</div></section>`;
}

function card(query) {
  return `<article class="card"><div class="card-top"><div><span class="row">${esc(query.tests)}</span><h2>${esc(query.query_id)}</h2></div><span class="pill">${esc(query.data_condition)}</span></div><div class="grid"><section><h3>Question</h3><p>${esc(query.query)}</p></section><section><h3>Expected outcome</h3><p>${esc(query.expected_behavior)}</p></section></div>${responseBlock(query)}</article>`;
}

init().catch(error => { document.querySelector('#cards').innerHTML = `<div class="empty">Could not load BSH data: ${esc(error.message)}</div>`; });
