// Runs the generated dashboard in jsdom with a mock Plotly and checks it against pandas numbers.
const {JSDOM} = require('jsdom');
const fs = require('fs');
const [,, htmlPath, expectPath] = process.argv;
const E = JSON.parse(fs.readFileSync(expectPath, 'utf8'));
let failed = 0;
const ok = (c, m) => { if (!c) { failed++; console.log('FAIL: ' + m); } };
const near = (a, b) => Math.abs(a - b) < 1e-6 * Math.max(1, Math.abs(b));
(async () => {
  const dom = await JSDOM.fromFile(htmlPath, {runScripts: 'dangerously', pretendToBeVisual: true});
  await new Promise(r => setTimeout(r, 300));
  const w = dom.window, d = w.document, Q = w.__qp;
  ok(Q, 'app did not start: ' + (w.__err || ''));
  const div = id => d.querySelectorAll('#grid .card')[id].querySelector('.body');
  const data = id => div(id).__data;
  const kpiText = () => [...d.querySelectorAll('.kpi .v')].map(e => e.textContent);
  const change = el => el.dispatchEvent(new w.Event('change', {bubbles: true}));

  // 1. initial state
  ok(Q.rows().length === E.n, 'row count');
  ok(near(Q.aggregate('sum', Q.rows(), 'sales'), E.sales_sum), 'sum sales');
  ok(kpiText()[0] === Q.fmt(E.sales_sum, 'int', '$'), 'kpi 0 text ' + kpiText()[0]);
  ok(near(Q.aggregate('distinct', Q.rows(), 'city'), 3), 'distinct city');
  ok(kpiText()[1] === Q.fmt(E.margin, 'pct'), 'ratio kpi ' + kpiText()[1] + ' vs ' + Q.fmt(E.margin, 'pct'));
  ok(d.querySelector('.kpi.bad,.kpi.warn,.kpi.ok'), 'target colouring');
  ok(d.querySelector('.kpi svg'), 'sparkline');
  const bar = data(0)[0];
  ok(JSON.stringify(bar.x) === JSON.stringify(E.bar_cats), 'bar categories ' + bar.x);
  ok(bar.y.every((v, i) => near(v, E.bar_vals[i])), 'bar values ' + bar.y);
  const line = data(1)[0];
  ok(line.x.length === E.months.length && line.y.every((v, i) => near(v, E.month_vals[i])), 'line by month');
  ok(data(2)[0].type === 'pie' && data(2)[0].hole === 0.5, 'donut');
  ok(data(3).length === 3 && data(3)[0].mode === 'markers', 'scatter series');
  ok(data(4)[0].type === 'histogram', 'hist');
  ok(data(5)[0].type === 'heatmap' && data(5)[0].z.length === 2, 'heatmap');
  ok(data(6)[0].type === 'treemap', 'treemap');
  ok(data(7)[0].type === 'box', 'box');
  ok(div(8).querySelectorAll('tbody tr').length === 3, 'table rows');
  ok(div(8).querySelector('tfoot').textContent.includes(Q.fmt(E.sales_sum, 'auto')), 'table total');

  // 2. category slicer
  const cb = [...d.querySelectorAll('.slicer input[type=checkbox]')].find(x => x.value === 'Pune');
  cb.checked = true; change(cb);
  ok(Q.rows().length === E.pune_n, 'Pune rows ' + Q.rows().length);
  ok(near(Q.aggregate('sum', Q.rows(), 'sales'), E.pune_sales), 'Pune sales');
  ok(JSON.stringify(data(0)[0].x) === JSON.stringify(['Pune']), 'bar filtered by slicer');
  ok(d.querySelector('.badge').textContent === 'Pune', 'badge');
  cb.checked = false; change(cb);
  ok(Q.rows().length === E.n, 'slicer cleared');

  // 3. date + numeric range slicers
  const dates = d.querySelectorAll('.slicer input[type=date]');
  dates[0].value = E.d_lo; dates[1].value = E.d_hi; change(dates[0]);
  ok(Q.rows().length === E.date_n, 'date rows ' + Q.rows().length + ' vs ' + E.date_n);
  dates[0].value = ''; dates[1].value = ''; change(dates[0]);
  const nums = d.querySelectorAll('.slicer input[type=number]');
  nums[0].value = String(E.s_lo); change(nums[0]);
  ok(Q.rows().length === E.num_n, 'numeric range rows ' + Q.rows().length + ' vs ' + E.num_n);
  d.querySelector('#reset').click();
  ok(Q.rows().length === E.n && !Object.keys(Q.state.slicers).length, 'reset');

  // 4. cross-filtering from the donut
  data(2); div(2).__h.plotly_click({points: [{label: 'Delhi'}]});
  ok(Q.rows().length === E.delhi_n, 'cross-filter rows ' + Q.rows().length);
  ok(near(Q.aggregate('sum', Q.rows(), 'sales'), E.delhi_sales), 'cross-filter kpi');
  ok(data(0)[0].x.length === 1, 'other visual filtered');
  ok(data(2)[0].labels.length === 3 && data(2)[0].pull.some(p => p > 0), 'own visual keeps all slices, selected pulled');
  ok(d.querySelectorAll('#grid .card')[2].textContent.includes('Clear'), 'clear button');
  div(2).__h.plotly_click({points: [{label: 'Delhi'}]});
  ok(Q.rows().length === E.n, 'click again clears');

  // 5. drill-down on bar (region > city)
  const drill = d.querySelectorAll('#grid .card')[9] ? 9 : -1;
  ok(drill === 9, 'drill visual exists');
  ok(JSON.stringify(data(9)[0].x) === JSON.stringify(E.regions), 'drill level 1 ' + data(9)[0].x);
  div(9).__h.plotly_click({points: [{x: 'West'}]});
  ok(JSON.stringify(data(9)[0].x.slice().sort()) === JSON.stringify(['Mumbai', 'Pune']), 'drill level 2 ' + data(9)[0].x);
  ok(Q.rows().length === E.n, 'drill does not filter other visuals');
  [...d.querySelectorAll('#grid .card')[9].querySelectorAll('button')].find(b => b.textContent.includes('Up')).click();
  ok(JSON.stringify(data(9)[0].x) === JSON.stringify(E.regions), 'drill up');

  // 6. table sort
  const th = div(8).querySelectorAll('th')[0]; th.dispatchEvent(new w.Event('click'));
  ok(div(8).querySelector('tbody td').textContent === 'Delhi' || div(8).querySelector('tbody td').textContent === 'Pune', 'table re-sorted');

  // 7. empty state
  const cb2 = [...d.querySelectorAll('.slicer input[type=checkbox]')].find(x => x.value === 'Pune');
  cb2.checked = true; change(cb2);
  nums[0].value = '99999999'; change(nums[0]);
  ok(Q.rows().length === 0 && data(0).length === 0, 'empty state draws no data');
  ok(div(8).textContent.includes('No data'), 'table empty message');

  console.log(failed ? failed + ' check(s) failed' : 'JS OK');
  process.exit(failed ? 1 : 0);
})().catch(e => { console.log('ERROR ' + e.stack); process.exit(2); });
