/* MEQ-07 page: all charts are drawn from the embedded statistics (window.MEQ07). */
(function () {
  'use strict';
  var D = window.MEQ07, C = D.colors, G = D.diag, MON = D.monitor;
  var SEAS = ['ano', 'DJF', 'MAM', 'JJA', 'SON'];
  var SL = { ano: 'Período todo', DJF: 'Dez–fev', MAM: 'Mar–mai', JJA: 'Jun–ago', SON: 'Set–nov', todos: 'Período todo',
    independentes: 'Meses independentes', selecao: 'Nov/21 e out/22', fora_nov2021: 'Fora de nov/2021', nov2021: 'Nov/2021', out2022: 'Out/2022' };
  var PN = { P0_LiDAR: 'P0 · LiDAR', LPI_LiDAR: 'Porto-Ilha · LiDAR', P1_SODAR: 'P1 · SODAR' };
  var ORDER = ['LPI_LiDAR', 'P0_LiDAR', 'P1_SODAR'];
  var MES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  var FONT = { family: 'Arial, Helvetica, sans-serif', size: 11, color: '#1a1a1a' };
  function $(id) { return document.getElementById(id); }
  function fmt(v, d, sign) {
    if (v === null || v === undefined || !isFinite(v)) return '—';
    d = d === undefined ? 2 : d;
    var s = Math.abs(v).toLocaleString('pt-BR', { minimumFractionDigits: d, maximumFractionDigits: d });
    var zero = Number(Math.abs(v).toFixed(d)) === 0;
    return (v < 0 && !zero ? '−' : sign && !zero ? '+' : '') + s;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function title(s) { return s.toLowerCase().replace(/(^|[\s\/(-])([a-zà-ú])/g, function (m, a, b) { return a + b.toUpperCase(); }).replace('Inmet A', 'INMET').replace(/Parnaiba/, 'Parnaíba').replace(/Sao /, 'São ').replace(/Joao/, 'João').replace(/Mossoro/, 'Mossoró').replace(/Cape Lighthouse/, 'farol'); }
  function ml(m) { return MES[+m.slice(5, 7) - 1] + '/' + m.slice(2, 4); }
  function table(t) { return (t.rows || []).map(function (r) { var o = {}; t.cols.forEach(function (c, i) { o[c] = r[i]; }); return o; }); }
  var SC = table(D.scores), CY = table(D.cyc), CU = table(D.curves), MO = table(D.monthly);
  function find(a, q) { return a.filter(function (r) { return Object.keys(q).every(function (k) { return r[k] === q[k]; }); }); }
  function one(a, q) { return find(a, q)[0]; }
  function ramp(p, t) { var a = D.pal[p]; t = Math.max(0, Math.min(1, t)); return a[Math.round(t * (a.length - 1))]; }
  function instName(i) { return PN[i] || title((one(SC, { instrument: i }) || { label: i }).label); }
  function monthsOf(s) { return s ? s.split(' ').map(ml).join(', ') : ''; }
  function seg(el, items, cur, fn) {
    el.innerHTML = items.map(function (x) { return '<button type="button" data-v="' + x[0] + '" aria-pressed="' + (x[0] === cur) + '" class="' + (x[0] === cur ? 'active' : '') + '">' + x[1] + '</button>'; }).join('');
    el.onclick = function (e) {
      var b = e.target.closest('button'); if (!b) return;
      Array.prototype.forEach.call(el.children, function (c) { c.classList.toggle('active', c === b); c.setAttribute('aria-pressed', c === b); });
      fn(b.dataset.v);
    };
  }
  function options(el, items, cur) { el.innerHTML = items.map(function (x) { return '<option value="' + x[0] + '"' + (x[0] === cur ? ' selected' : '') + '>' + x[1] + '</option>'; }).join(''); }

  // ---------- tooltip for hand-drawn figures ----------
  var tip = $('tip');
  document.addEventListener('mousemove', function (e) {
    var n = e.target.closest ? e.target.closest('[data-tip]') : null;
    if (!n) { tip.style.display = 'none'; return; }
    tip.textContent = n.getAttribute('data-tip'); tip.style.display = 'block';
    tip.style.left = Math.min(e.clientX + 12, window.innerWidth - tip.offsetWidth - 8) + 'px'; tip.style.top = (e.clientY + 14) + 'px';
  });

  // ---------- Plotly helpers (same conventions as the main report) ----------
  function axis(o) {
    return Object.assign({ showline: true, linecolor: '#1a1a1a', linewidth: 0.8, ticks: 'outside', ticklen: 3, tickwidth: 0.8,
      tickcolor: '#1a1a1a', showgrid: false, zeroline: false, automargin: true }, o || {});
  }
  function plot(id, traces, lay, emptyMsg) {
    var n = $(id); if (!n) return;
    if (!window.Plotly) { n.innerHTML = '<div class="empty">Biblioteca de gráficos não encontrada. Abra a página dentro da pasta results/report.</div>'; return; }
    // An empty selection stays a (blank) Plotly figure: purging it can break a redraw still pending.
    if (!traces.length) lay = { xaxis: { visible: false }, yaxis: { visible: false }, annotations: [{ xref: 'paper', yref: 'paper', x: .5, y: .5, showarrow: false, font: { size: 12, color: '#5c5c5c' }, text: emptyMsg || 'Sem dados para esta seleção.' }] };
    var base = { font: FONT, separators: ',.', paper_bgcolor: '#fff', plot_bgcolor: '#fff', margin: { l: 52, r: 12, t: 40, b: 40 }, hovermode: 'x unified',
      hoverlabel: { font: FONT, bgcolor: '#fff', bordercolor: '#1a1a1a' }, legend: { orientation: 'h', y: 1.02, yanchor: 'bottom', x: 0, font: { size: 11 } }, showlegend: traces.length > 1 };
    lay = lay || {};
    Object.keys(lay).forEach(function (k) { base[k] = /^[xy]axis/.test(k) ? axis(lay[k]) : lay[k]; });
    if (!base.xaxis) base.xaxis = axis(); if (!base.yaxis) base.yaxis = axis();
    Plotly.react(n, traces, base, { displaylogo: false, responsive: true, displayModeBar: window.innerWidth < 900 ? false : 'hover',
      modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d', 'zoomIn2d', 'zoomOut2d'], toImageButtonOptions: { format: 'svg', filename: 'meq07_' + id } });
  }
  function yt(t) { return { title: { text: t, font: { size: 11 } } }; }
  function with_(a, b) { return Object.assign({}, a, b); }
  var NAME = { obs: 'Observação', EXP03: 'EXP03', ERA5: 'ERA5' };
  function line(src) { return src === 'obs' ? { color: C.OBS, width: 2 } : src === 'ERA5' ? { color: C.ERA5, width: 2, dash: 'dash' } : { color: C.EXP03, width: 2 }; }
  function tr(src, x, y, o) { return Object.assign({ name: NAME[src], x: x, y: y, mode: 'lines', line: line(src), hovertemplate: '%{y:.2f}' }, o || {}); }
  function col(src) { return src === 'obs' ? C.OBS : C[src]; }

  // ---------- SVG map ----------
  var B = D.bbox, MW = 520, MH = MW * (B[3] - B[2]) / (B[1] - B[0]);
  function px(lon) { return (lon - B[0]) / (B[1] - B[0]) * MW; }
  function py(lat) { return (B[3] - lat) / (B[3] - B[2]) * MH; }
  // Porto-Ilha and ANM-1 are close together: one label goes below-left, the other above-right
  function lab(k, X, Y, o) { return k === 'LPI' ? 'x="' + (X - o) + '" y="' + (Y + o + 8) + '" text-anchor="end"' : 'x="' + (X + o) + '" y="' + (Y - o + 2) + '"'; }
  function path(list, close) { return list.map(function (p) { return 'M' + p.map(function (q) { return px(q[0]).toFixed(1) + ' ' + py(q[1]).toFixed(1); }).join('L') + (close ? 'Z' : ''); }).join(''); }
  function mapSvg(inner, raster, label) {
    var g = '';
    [-45, -42, -39, -36].forEach(function (x) { g += '<line x1="' + px(x) + '" x2="' + px(x) + '" y1="0" y2="' + MH + '" stroke="#e4e4e4"/><text x="' + (px(x) + 3) + '" y="' + (MH - 4) + '" font-size="10" fill="#5c5c5c">' + (-x) + '°O</text>'; });
    [0, -3, -6].forEach(function (y) { g += '<line y1="' + py(y) + '" y2="' + py(y) + '" x1="0" x2="' + MW + '" stroke="#e4e4e4"/><text x="3" y="' + (py(y) - 3) + '" font-size="10" fill="#5c5c5c">' + (y ? -y + '°S' : '0°') + '</text>'; });
    return '<svg viewBox="0 0 ' + MW + ' ' + MH.toFixed(0) + '" role="img" aria-label="' + label + '" font-family="Arial">' +
      (raster ? '' : '<path d="' + path(D.geo.land, true) + '" fill="#f3f1ec" fill-rule="evenodd"/>') + (raster || '') + g +
      '<path d="' + path(D.geo.states) + '" fill="none" stroke="#b5b5b5" stroke-width=".6"/><path d="' + path(D.geo.coastline) + '" fill="none" stroke="#1a1a1a" stroke-width=".9"/>' + inner + '</svg>';
  }

  // ---------- 1. simulation ----------
  function d(s) { return new Date(s.replace('Z', ':00Z')); }
  function day(s) { var x = s.slice(0, 10).split('-'); return x[2] + '/' + x[1] + '/' + x[0]; }
  function initSim() {
    if (!MON) { $('sim-bar').innerHTML = '<div class="empty">Monitor indisponível nesta geração da página.</div>'; return; }
    drawSim(MON, false);
    if (window.fetch) fetch('https://raw.githubusercontent.com/daniloceano/mpas-meqbr-experiments/monitor/status.json', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (s) { if (s && s.generated_utc >= MON.generated_utc) { s.history = MON.history; drawSim(s, true); } })
      .catch(function () { /* offline: the embedded snapshot stays */ });
  }
  function drawSim(S, live) {
    var W = 1000, last = S.decisions[S.decisions.length - 1].sim_days_total, x = function (v) { return 10 + v / last * (W - 20); };
    var auth = S.decisions.filter(function (q) { return q.authorized; }).pop();
    var s = '<svg class="simbar" viewBox="0 0 ' + W + ' 84" font-family="Arial" role="img" aria-label="Avanço da simulação"><rect x="10" y="30" width="' + (W - 20) + '" height="14" fill="#efefef"/>' +
      '<rect x="10" y="30" width="' + (x(auth.sim_days_total) - 10) + '" height="14" fill="#cfd8c4"/><rect x="10" y="30" width="' + (x(S.sim_days) - 10) + '" height="14" fill="' + C.EXP03 + '"/>';
    S.decisions.forEach(function (q, i) {
      var X = x(q.sim_days_total), a = i === S.decisions.length - 1 ? 'end' : 'middle';
      s += '<line x1="' + X + '" x2="' + X + '" y1="25" y2="50" stroke="#1a1a1a"/><text x="' + X + '" y="64" font-size="12.5" text-anchor="' + a + '">' + day(q.label) + '</text><text x="' + X + '" y="79" font-size="11.5" fill="#5c5c5c" text-anchor="' + a + '">' + (q.sim_days_left <= 0 ? 'concluído' : q.authorized ? 'previsto para ' + day(q.eta).slice(0, 5) : 'não autorizado') + '</text>';
    });
    s += '<text x="10" y="64" font-size="12.5">21/10/2021</text><text x="' + Math.min(x(S.sim_days), W - 120) + '" y="20" font-size="13" font-weight="700" text-anchor="middle">' + day(S.sim_now) + '</text></svg>';
    $('sim-bar').innerHTML = s;
    $('head-pct').textContent = fmt(auth.pct, 0) + ' %';
    var f = [[fmt(S.sim_days, 0) + ' de ' + fmt(auth.sim_days_total, 0), 'dias simulados até o ponto autorizado'], [fmt(S.rate_24h, 1), 'dias simulados por dia, últimas 24 h'],
      [day(auth.eta), 'chegada estimada a ' + day(auth.label)], [fmt(S.lbc_slack_days, 0) + ' dias', 'de contorno pronto à frente da rodada'], [fmt(S.used_prod_tb, 1) + ' TB', 'usados; ' + fmt(S.disk_free_tb, 0) + ' TB livres'], [fmt(S.n_restarts, 0), 'pontos de reinício gravados']];
    $('sim-facts').innerHTML = f.map(function (q) { return '<div><b>' + q[0] + '</b>' + q[1] + '</div>'; }).join('');
    var g = S.generated_utc.replace('T', ' ').replace('Z', ' UTC');
    $('sim-alerts').innerHTML = '<p class="status' + (S.alerts.length ? '' : '') + '">' + (live ? 'Monitor lido ao abrir a página' : 'Cópia do monitor') + ', de ' + g + '. ' +
      (S.alerts.length ? 'Alertas ativos: ' + S.alerts.map(function (a) { return esc(a.msg); }).join('; ') + '.' : 'Nenhum alerta ativo.') + '</p>';
    var L = S.legs.filter(function (q) { return q.rate; });
    plot('c-legs', [{ type: 'bar', x: L.map(function (q) { return ml(q.tag); }), y: L.map(function (q) { return q.rate; }), marker: { color: L.map(function (q) { return q.done ? C.EXP03 : '#cfd8c4'; }) }, hovertemplate: '%{y:.1f} dias/dia<extra></extra>' }],
      { yaxis: yt('dias simulados / dia'), xaxis: { tickangle: -60, tickfont: { size: 10 } }, bargap: .25, margin: { l: 48, r: 8, t: 10, b: 50 } });
    var X = [], Y = [], prev = null;
    S.history.forEach(function (h) { var t = d(h[0]); if (prev && t - prev > 864e5) { X.push(new Date(+prev + 1)); Y.push(null); } X.push(t); Y.push(h[1]); prev = t; });
    plot('c-rate', [{ x: X, y: Y, mode: 'lines', connectgaps: false, line: { color: C.EXP03, width: 1.8 }, hovertemplate: '%{y:.1f} dias/dia<extra></extra>' }],
      { yaxis: with_(yt('dias simulados / dia'), { rangemode: 'tozero' }), xaxis: { tickformat: '%d/%m' }, margin: { l: 48, r: 8, t: 10, b: 50 } });
    haveTable(S);
  }
  function haveTable(S) {
    var ms = []; for (var y = 2021, m = 11; y * 12 + m <= 2023 * 12 + 11; m++) { if (m > 12) { m = 1; y++; } ms.push(y + '-' + ('0' + m).slice(-2)); }
    function cell(v, t) { return '<td data-tip="' + t + '" style="background:' + (v > 0 ? 'rgba(25,80,166,' + (.18 + .72 * Math.min(1, v / 100)) + ')' : '#f3f3f3') + '"></td>'; }
    function row(n, f) { return '<tr><th scope="row">' + n + '</th>' + ms.map(function (k) { var v = f(k); return cell(v, n + ', ' + ml(k) + ': ' + (v > 0 ? fmt(v, 0) + ' %' : 'sem dados')); }).join('') + '</tr>'; }
    function simPct(k) { var a = new Date(k + '-01T00:00Z'), b = new Date(a); b.setUTCMonth(b.getUTCMonth() + 1); return 100 * Math.max(0, Math.min(1, (d(S.sim_now) - a) / (b - a))); }
    var h = '<table class="have"><thead><tr><th></th>' + ms.map(function (k, i) { return '<th>' + MES[+k.slice(5) - 1].charAt(0).toUpperCase() + (i === 0 || k.slice(5) === '01' ? '<br>' + k.slice(2, 4) : '<br>&nbsp;') + '</th>'; }).join('') + '</tr></thead><tbody>';
    h += row('EXP03 simulada', simPct) + row('EXP03 nos sítios', function (k) { return G.months.indexOf(k) >= 0 ? 100 : 0; }) + row('ERA5 horário 10/100 m', function (k) { return G.era5_months.indexOf(k) >= 0 ? 100 : 0; });
    var st = D.avail.filter(function (a) { return /isd|inmet|aero|synop|station/i.test(a.id + a.kind) && !/profiler|lidar|sodar|plat|anm/i.test(a.id + a.kind); });
    D.avail.filter(function (a) { return st.indexOf(a) < 0; }).forEach(function (a) { h += row(esc(a.label), function (k) { return a.pct[k] || 0; }); });
    if (st.length) h += row('Estações a 10 m (média de ' + st.length + ')', function (k) { var s = 0; st.forEach(function (a) { s += a.pct[k] || 0; }); return s / st.length; });
    $('c-have').innerHTML = h + '</tbody></table>';
  }

  // ---------- 2. exploration ----------
  var site = 'LPI', xs = 'ano';
  function sname(k) { return k === 'P0' ? 'P0 / P1' : k === 'LPI' ? 'Porto-Ilha' : k === 'ANM' ? 'ANM-1' : title(G.sites[k].name); }
  function initExplore() {
    drawSites(); seg($('x-season'), SEAS.map(function (s) { return [s, SL[s]]; }), xs, function (v) { xs = v; drawSeason(); }); drawSite();
  }
  function drawSites() {
    var ks = Object.keys(G.sites), v = ks.map(function (k) { return G.sites[k].season.ano.mean; }), lo = Math.min.apply(0, v), hi = Math.max.apply(0, v), s = '';
    ks.sort(function (a, b) { return (a === site) - (b === site); }).forEach(function (k) {
      var q = G.sites[k], X = px(q.lon), Y = py(q.lat), f = ramp('batlow', (q.season.ano.mean - lo) / (hi - lo)), sel = k === site;
      var big = k === 'P0' || k === 'LPI' || k === 'ANM' || sel;
      s += '<g class="site' + (sel ? ' sel' : '') + '" tabindex="0" role="button" data-k="' + k + '" data-tip="' + esc(sname(k)) + ': ' + fmt(q.season.ano.mean, 1) + ' m/s a 100 m"><circle cx="' + X + '" cy="' + Y + '" r="13" fill="transparent"/>' +
        (q.surface === 'ocean' ? '<circle class="mk" cx="' + X + '" cy="' + Y + '" r="6.5"' : '<rect class="mk" x="' + (X - 5.5) + '" y="' + (Y - 5.5) + '" width="11" height="11"') + ' fill="' + f + '" stroke="#1a1a1a" stroke-width="' + (sel ? 2.6 : 1) + '"/>' +
        (big ? '<text ' + lab(k, X, Y, 10) + ' font-size="12" font-weight="' + (sel ? 700 : 400) + '" stroke="#fff" stroke-width="3" paint-order="stroke">' + esc(sname(k)) + '</text>' : '') + '</g>';
    });
    $('m-sites').innerHTML = mapSvg(s, '', 'Mapa dos pontos extraídos');
    Array.prototype.forEach.call(document.querySelectorAll('#m-sites .site'), function (n) {
      function go() { site = n.dataset.k; drawSites(); drawSite(); }
      n.onclick = go; n.onkeydown = function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
    });
  }
  function drawSite() {
    var q = G.sites[site], a = q.season.ano, M = G.months, x = M.map(ml), m = q.monthly;
    $('x-name').textContent = sname(site);
    $('x-facts').innerHTML = [[fmt(a.mean, 1) + ' m/s', 'velocidade média a 100 m'], [fmt(a.wpd, 0) + ' W/m²', 'densidade de potência a 100 m'], [fmt(100 * a.cf150, 0) + ' %', 'fator de capacidade idealizado a 150 m'],
      [fmt(a.k, 1), 'fator de forma k de Weibull (maior = vento mais constante)'], [fmt(100 * a.below3, 1) + ' %', 'das horas abaixo de 3 m/s (turbina parada)'], [fmt(100 * a.rated, 0) + ' %', 'das horas em potência nominal'],
      [q.surface === 'ocean' ? 'Oceânica' : 'Terrestre', 'célula a ' + fmt(q.distance_km, 1) + ' km do ponto'], [fmt(m.sst.reduce(function (s, v) { return s + v; }, 0) / m.sst.length, 1) + ' °C', 'temperatura média da superfície']]
      .map(function (f) { return '<div><b>' + f[0] + '</b>' + f[1] + '</div>'; }).join('');
    var all = [].concat.apply([], q.month_hour), lo = Math.min.apply(0, all), hi = Math.max.apply(0, all);
    var h = '<table class="heat"><thead><tr><th></th>'; for (var i = 0; i < 24; i++) h += '<th>' + (i % 3 ? '' : i + 'h') + '</th>';
    h += '</tr></thead><tbody>' + q.month_hour.map(function (r, j) { return '<tr><th scope="row">' + x[j] + '</th>' + r.map(function (v, k) { return '<td data-tip="' + x[j] + ', ' + k + 'h: ' + fmt(v, 1) + ' m/s" style="background:' + ramp('batlow', (v - lo) / (hi - lo)) + '"></td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table>';
    $('c-heat').innerHTML = h + '<div class="colorbar small"><span>' + fmt(lo, 1) + '</span><span class="bar" style="background:linear-gradient(90deg,' + D.pal.batlow.join(',') + ')"></span><span>' + fmt(hi, 1) + ' m/s</span></div>';
    plot('c-month', [{ x: x, y: m.p10, mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' }, { x: x, y: m.p90, mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(95,120,67,.18)', name: 'P10–P90', hoverinfo: 'skip' },
      tr('EXP03', x, m.v), tr('ERA5', x, m.era, { mode: 'lines+markers', marker: { size: 4, color: C.ERA5 } })], { yaxis: with_(yt('m/s a 100 m'), { rangemode: 'tozero' }), xaxis: { tickangle: -60, tickfont: { size: 10 } } });
    drawSeason();
  }
  function roseSvg(list, W) {
    var cols = [ramp('batlow', .05), ramp('batlow', .35), ramp('batlow', .65), ramp('batlow', .95)], n = list.length, R = 92, out = '', max = 0;
    list.forEach(function (q) { if (q[1]) for (var i = 0; i < 16; i++) { var s = 0; q[1].forEach(function (c) { s += c[i]; }); max = Math.max(max, s); } });
    max = Math.ceil(max * 10) / 10;
    list.forEach(function (q, j) {
      var cx = 125 + j * 250, cy = 128;
      [.5, 1].forEach(function (f) { out += '<circle cx="' + cx + '" cy="' + cy + '" r="' + R * f + '" fill="none" stroke="#d4d4d4"/><text x="' + (cx + 4) + '" y="' + (cy - R * f - 2) + '" font-size="10" fill="#5c5c5c">' + fmt(100 * max * f, 0) + '%</text>'; });
      [['N', 0, -R - 14], ['L', R + 12, 4], ['S', 0, R + 16], ['O', -R - 12, 4]].forEach(function (t) { out += '<text x="' + (cx + t[1] - (t[0] === 'N' ? 12 : 0)) + '" y="' + (cy + t[2]) + '" font-size="11" text-anchor="middle">' + t[0] + '</text>'; });
      if (q[1]) for (var i = 0; i < 16; i++) { var r0 = 0, a0 = (i * 22.5 - 9 - 90) * Math.PI / 180, a1 = (i * 22.5 + 9 - 90) * Math.PI / 180;
        q[1].forEach(function (c, k) { var r1 = r0 + c[i] / max * R; if (c[i] > .0005) { var P = function (r, a) { return (cx + r * Math.cos(a)).toFixed(1) + ' ' + (cy + r * Math.sin(a)).toFixed(1); };
          out += '<path data-tip="' + (i * 22.5) + '°, ' + ['0–4', '4–8', '8–12', '> 12'][k] + ' m/s: ' + fmt(100 * c[i], 1) + ' %" d="M' + P(r0, a0) + 'L' + P(r1, a0) + 'A' + r1 + ' ' + r1 + ' 0 0 1 ' + P(r1, a1) + 'L' + P(r0, a1) + 'A' + r0 + ' ' + r0 + ' 0 0 0 ' + P(r0, a0) + 'Z" fill="' + cols[k] + '" stroke="#fff" stroke-width=".6"/>'; } r0 = r1; }); }
      else out += '<text x="' + cx + '" y="' + cy + '" font-size="11" text-anchor="middle">sem direção</text>';
      if (q[0]) out += '<text x="' + cx + '" y="14" font-size="12" font-weight="700" text-anchor="middle">' + q[0] + '</text>';
    });
    ['0–4', '4–8', '8–12', '> 12 m/s'].forEach(function (t, k) { out += '<rect x="' + (14 + k * 56) + '" y="252" width="10" height="10" fill="' + cols[k] + '"/><text x="' + (28 + k * 56) + '" y="261" font-size="11">' + t + '</text>'; });
    return '<svg viewBox="0 0 ' + Math.max(250, n * 250) + ' 268" style="max-width:' + W + 'px;margin:auto" font-family="Arial" role="img" aria-label="Rosa dos ventos">' + out + '</svg>';
  }
  function drawSeason() {
    var q = G.sites[site]; $('c-rose').innerHTML = roseSvg([['', q.roses[xs]]], 290);
    var p = q.profile[xs];
    plot('c-prof', [{ name: 'Dia', x: p.day, y: p.z, mode: 'lines+markers', line: { color: '#A1611C', width: 2 }, marker: { size: 6 } }, { name: 'Noite', x: p.night, y: p.z, mode: 'lines+markers', line: { color: '#1950A6', width: 2 }, marker: { size: 6 } }]
      .map(function (t) { t.hovertemplate = '%{x:.1f} m/s a %{y:.0f} m<extra>' + t.name + '</extra>'; return t; }), { hovermode: 'closest', xaxis: yt('m/s'), yaxis: with_(yt('altura (m)'), { range: [0, 265] }) });
    var s = q.surface_cycle[xs], h = s.hfx.map(function (_, i) { return i; });
    plot('c-surf', [{ name: 'Calor sensível', y: s.hfx, line: { color: '#883007', width: 2 } }, { name: 'Calor latente', y: s.lh, line: { color: '#3394C3', width: 2 } }, { name: '(TSM − T2m) × 10', y: s.dT.map(function (v) { return v * 10; }), line: { color: '#4D4D4D', width: 2, dash: 'dot' } }]
      .map(function (t) { t.x = h; t.mode = 'lines'; t.hovertemplate = '%{y:.0f}'; return t; }), { xaxis: with_(yt('hora local'), { dtick: 3 }), yaxis: with_(yt('W/m² (ou °C × 10)'), { zeroline: true, zerolinecolor: '#b5b5b5' }) });
  }

  // ---------- 3. validation ----------
  var METRICS = [['bias', 'Viés (m/s)', 2, 1], ['rmse', 'RMSE (m/s)', 2], ['crmse', 'RMSE sem viés (m/s)', 2], ['r', 'Correlação', 2, 0, 1], ['std_ratio', 'Razão dos desvios-padrão', 2, 2], ['wpd_rel_bias_pct', 'Viés da densidade de potência (%)', 0, 1]];
  var GR = ['todos', 'DJF', 'MAM', 'JJA', 'SON'], inst = 'LPI_LiDAR';
  function instruments() { var s = ORDER.slice(); SC.forEach(function (r) { if (s.indexOf(r.instrument) < 0) s.push(r.instrument); }); return s; }
  function hh(i) { return PN[i] ? 100 : 10; }
  function initValid() { options($('v-metric'), METRICS.map(function (m) { return [m[0], m[1]]; }), 'bias'); $('v-metric').onchange = $('v-sample').onchange = drawTable; drawTable(); drawInst(); }
  function drawTable() {
    var mk = $('v-metric').value, sm = $('v-sample').value, M = METRICS.filter(function (m) { return m[0] === mk; })[0];
    function cost(v) { return M[4] ? -v : M[3] === 2 ? Math.abs(Math.log(v)) : Math.abs(v); }
    var h = '<table class="scorecard"><thead><tr><th>' + M[1] + '</th>' + GR.map(function (g) { return '<th>' + SL[g] + '</th>'; }).join('') + '</tr></thead><tbody>', grp = '';
    instruments().forEach(function (i) {
      var g = PN[i] ? 'Perfiladores, 100 m' : 'Estações, 10 m'; if (g !== grp) { h += '<tr class="group"><th colspan="6">' + g + '</th></tr>'; grp = g; }
      h += '<tr data-i="' + i + '" tabindex="0" class="' + (i === inst ? 'sel' : '') + '"><th scope="row">' + esc(instName(i)) + '</th>' + GR.map(function (q) {
        var x = one(SC, { instrument: i, group: q, height_m: hh(i), sample: sm, source: 'EXP03' }); if (!x || x[mk] === null || x[mk] === undefined) return '<td class="na">—</td>';
        var t = 'n = ' + fmt(x.n, 0) + ' h; ' + monthsOf(x.months);
        if (sm === 'comum_era5') { var e = one(SC, { instrument: i, group: q, height_m: hh(i), sample: sm, source: 'ERA5' }), w = cost(x[mk]) < cost(e[mk]);
          return '<td data-tip="' + t + '" class="' + (w ? 'gain' : 'loss') + '">' + (w ? '<b>' : '') + fmt(x[mk], M[2], M[3] === 1) + (w ? '</b>' : '') + ' / ' + (w ? '' : '<b>') + fmt(e[mk], M[2], M[3] === 1) + (w ? '' : '</b>') + '</td>'; }
        var bg = M[3] === 1 ? ramp('vik', .5 + .32 * Math.max(-1, Math.min(1, x[mk] / (mk === 'bias' ? 2.5 : 100)))) : '#f6f6f6';
        return '<td data-tip="' + t + '" style="background:' + bg + '">' + fmt(x[mk], M[2], M[3] === 1) + '</td>'; }).join('') + '</tr>';
    });
    $('v-table').innerHTML = h + '</tbody></table>';
    Array.prototype.forEach.call($('v-table').querySelectorAll('tr[data-i]'), function (r) { function go() { inst = r.dataset.i; drawTable(); drawInst(); } r.onclick = go; r.onkeydown = function (e) { if (e.key === 'Enter') go(); }; });
  }
  function drawInst() {
    var V = G.validation[inst], m = V.monthly.exp03, ds = V.dist.common || V.dist.exp03, com = V.dist.common, mc = V.monthly.common;
    $('v-name').textContent = instName(inst);
    $('v-info').textContent = fmt(V.n, 0) + ' horas medidas com EXP03 (' + V.months.map(ml).join(', ') + '); ' + fmt(V.n_common, 0) + ' também com ERA5.';
    var b = ds.obs.hist.map(function (_, i) { return i + .5; }), hi = 0; ds.obs.hist.forEach(function (v, i) { if (v > .001 || ds.EXP03.hist[i] > .001) hi = i; });
    plot('c-hist', ['obs', 'EXP03'].concat(com ? ['ERA5'] : []).map(function (c) { return tr(c, b, ds[c].hist.map(function (v) { return 100 * v; }), { name: NAME[c] + (c === 'obs' ? '' : ' (' + fmt(100 * ds[c].overlap, 0) + ' % comum)'), line: with_(line(c), { shape: 'hvh' }), hovertemplate: '%{y:.1f} %' }); }),
      { xaxis: with_(yt('m/s'), { range: [0, hi + 2] }), yaxis: with_(yt('% das horas'), { rangemode: 'tozero' }) });
    var T = [tr('EXP03', m.months.map(ml), m.stats.EXP03.map(function (s) { return s.bias; }), { mode: 'lines+markers', marker: { size: 6 } })];
    if (mc.months.length) T.push(tr('ERA5', mc.months.map(ml), mc.stats.ERA5.map(function (s) { return s.bias; }), { mode: 'markers', marker: { size: 8, color: '#fff', line: { color: C.ERA5, width: 2 } } }));
    plot('c-mbias', T, { xaxis: { type: 'category', categoryorder: 'array', categoryarray: G.months.map(ml), tickangle: -60, tickfont: { size: 10 } }, yaxis: with_(yt('viés (m/s)'), { zeroline: true, zerolinecolor: '#1a1a1a', zerolinewidth: .8 }) });
    $('v-profwrap').style.display = V.profile ? '' : 'none';
    if (V.profile) { var ss = SEAS.filter(function (s) { return V.profile[s]; }), tr_ = [], lay = { hovermode: 'closest', annotations: [], margin: { l: 52, r: 12, t: 54, b: 40 }, legend: { orientation: 'h', y: 1.16, yanchor: 'bottom', x: 0 } };
      ss.forEach(function (s, i) { var p = V.profile[s], k = i ? i + 1 : '', w = 1 / ss.length;
        ['obs', 'EXP03'].forEach(function (c) { tr_.push(tr(c, p[c], p.z, { mode: 'lines+markers', marker: { size: 6 }, xaxis: 'x' + k, yaxis: 'y', showlegend: !i, hovertemplate: '%{x:.2f} m/s a %{y} m<extra>' + NAME[c] + '</extra>' })); });
        lay['xaxis' + k] = { domain: [i * w + .012, (i + 1) * w - .012], title: { text: 'm/s', font: { size: 11 } }, anchor: 'y', nticks: 4 };
        lay.annotations.push({ xref: 'paper', yref: 'paper', x: (i + .5) * w, y: 1.01, yanchor: 'bottom', showarrow: false, font: { size: 11 }, text: '<b>' + SL[s] + '</b><br>α ' + fmt(p.alpha_obs) + ' / ' + fmt(p.alpha_EXP03) }); });
      lay.yaxis = with_(yt('altura (m)'), { range: [30, 215] }); plot('c-vprof', tr_, lay); }
  }
  function drawLit() {
    function b(i, s) { return one(SC, { instrument: i, group: 'todos', height_m: 100, sample: 'comum_era5', source: s }).bias; }
    var R = [['NEWA, Europa (WRF 3 km)', -1.5, .02], ['Sul da África (ICON 3,3 km)', -1.8, -.1]].concat(ORDER.map(function (i) { return ['Aqui: ' + PN[i], b(i, 'ERA5'), b(i, 'EXP03')]; })).reverse(), y = R.map(function (r) { return r[0]; });
    plot('c-lit', R.map(function (r) { return { x: [r[1], r[2]], y: [r[0], r[0]], mode: 'lines', line: { color: '#b5b5b5', width: 1.5 }, showlegend: false, hoverinfo: 'skip' }; }).concat([
      { name: 'ERA5', x: R.map(function (r) { return r[1]; }), y: y, mode: 'markers', marker: { size: 11, color: '#fff', line: { color: '#6b6b6b', width: 2 } }, hovertemplate: 'ERA5: %{x:.2f} m/s<extra></extra>' },
      { name: 'Alta resolução', x: R.map(function (r) { return r[2]; }), y: y, mode: 'markers', marker: { size: 11, color: C.EXP03 }, hovertemplate: 'Alta resolução: %{x:.2f} m/s<extra></extra>' }]),
      { hovermode: 'closest', xaxis: with_(yt('viés médio (m/s)'), { zeroline: true, zerolinecolor: '#1a1a1a', zerolinewidth: .8 }), margin: { l: 190, r: 16, t: 40, b: 40 } });
  }

  // ---------- 4. diurnal cycle ----------
  function initDiurnal() {
    var I = ORDER.concat(instruments().filter(function (i) { return !PN[i] && one(CU, { instrument: i }); }));
    options($('d-inst'), I.map(function (i) { return [i, instName(i)]; }), 'P1_SODAR');
    $('d-inst').onchange = function () { dHeights(); drawDiur(); }; $('d-height').onchange = $('d-anom').onchange = drawDiur; $('d-group').onchange = drawDiur;
    dHeights(); $('d-group').value = 'fora_nov2021'; if (!$('d-group').value) $('d-group').selectedIndex = 0; drawDiur(); initCell();
  }
  function dHeights() {
    var i = $('d-inst').value, g = $('d-group').value, hs = PN[i] ? [50, 100, 150, 200] : [10];
    options($('d-height'), hs.map(function (h) { return [h, h + ' m']; }), 100);
    var gs = ['todos', 'fora_nov2021', 'independentes', 'nov2021', 'out2022', 'DJF', 'MAM', 'JJA', 'SON'].filter(function (q) { return one(CU, { instrument: i, group: q }); });
    options($('d-group'), gs.map(function (q) { return [q, SL[q]]; }), g);
  }
  function mean(a) { return a.reduce(function (s, v) { return s + v; }, 0) / a.length; }
  function drawDiur() {
    var i = $('d-inst').value, h = +$('d-height').value, g = $('d-group').value, an = $('d-anom').checked;
    var a = find(CU, { instrument: i, group: g, height_m: h, sample: 'exp03_todas_horas' }), e = find(CU, { instrument: i, group: g, height_m: h, sample: 'comum_era5' });
    var full = e.length && one(CY, { instrument: i, group: g, height_m: h, sample: 'comum_era5', source: 'obs' }).n >= .95 * one(CY, { instrument: i, group: g, height_m: h, sample: 'exp03_todas_horas', source: 'obs' }).n;
    function ser(rows, c) { var y = rows.map(function (r) { return r[c]; }), m = an ? mean(y) : 0; return y.map(function (v) { return v - m; }); }
    var x = a.map(function (r) { return r.local_hour; }), T = [tr('obs', x, ser(a, 'obs')), tr('EXP03', x, ser(a, 'EXP03'))];
    if (full) T.push(tr('ERA5', x, ser(e, 'ERA5')));
    plot('c-diur', T, { xaxis: with_(yt('hora local (UTC−3)'), { dtick: 3 }), yaxis: yt(an ? 'anomalia (m/s)' : 'm/s') });
    var c = one(CY, { instrument: i, group: g, height_m: h, sample: 'exp03_todas_horas', source: 'EXP03' });
    $('d-note').textContent = (c ? 'n = ' + fmt(c.n, 0) + ' h; ' + monthsOf(c.months) + '. ' : '') + (full ? '' : h !== 100 && PN[i] ? 'O ERA5 só é comparado a 100 m.' : 'ERA5 omitido: não cobre todas as horas deste período.');
    drawHodo(i, g); drawDTable(i, h);
  }
  function drawHodo(i, g) {
    var H = G.validation[i].hodograph, k = H[g] ? g : H.ano ? 'ano' : null, el = $('c-hodo');
    if (!k) { el.innerHTML = '<div class="empty">Sem direção medida e ERA5 em horas comuns suficientes.</div>'; $('h-note').textContent = ''; return; }
    var q = H[k], src = ['obs', 'ERA5', 'EXP03'], mx = 0; src.forEach(function (c) { q[c].u.concat(q[c].v).forEach(function (v) { mx = Math.max(mx, Math.abs(v)); }); });
    mx = Math.ceil(mx * 1.1 * 2) / 2; var S = 320, o = S / 2, f = (o - 26) / mx, s = '<line x1="10" x2="' + (S - 10) + '" y1="' + o + '" y2="' + o + '" stroke="#d4d4d4"/><line y1="10" y2="' + (S - 10) + '" x1="' + o + '" x2="' + o + '" stroke="#d4d4d4"/>';
    for (var r = 1; r <= mx; r++) s += '<circle cx="' + o + '" cy="' + o + '" r="' + r * f + '" fill="none" stroke="#ececec"/>' + '<text x="' + (o - r * f * .707) + '" y="' + (o + r * f * .707) + '" font-size="9.5" fill="#5c5c5c" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="middle">' + r + (r === 1 ? ' m/s' : '') + '</text>';
    src.forEach(function (c) { var P = q[c].u.map(function (u, j) { return [o + u * f, o - q[c].v[j] * f]; });
      s += '<path d="M' + P.map(function (p) { return p[0].toFixed(1) + ' ' + p[1].toFixed(1); }).join('L') + 'Z" fill="none" stroke="' + col(c) + '" stroke-width="2"' + (c === 'ERA5' ? ' stroke-dasharray="6 4"' : '') + '/>';
      P.forEach(function (p, j) { s += '<circle data-tip="' + NAME[c] + ', ' + j + 'h: u ' + fmt(q[c].u[j], 1, 1) + ', v ' + fmt(q[c].v[j], 1, 1) + ' m/s" cx="' + p[0] + '" cy="' + p[1] + '" r="' + (j % 6 ? 3 : 4.5) + '" fill="' + (j % 6 ? 'transparent' : col(c)) + '"/>';
        if (!(j % 6) && c === 'obs') s += '<text x="' + (p[0] + 6) + '" y="' + (p[1] - 5) + '" font-size="11" fill="#1a1a1a" stroke="#fff" stroke-width="3" paint-order="stroke">' + j + '</text>'; }); });
    s += '<text x="' + (S - 10) + '" y="' + (o - 5) + '" font-size="10.5" text-anchor="end">leste →</text><text x="' + (o + 5) + '" y="12" font-size="10.5">↑ norte</text>';
    el.innerHTML = '<svg viewBox="0 0 ' + S + ' ' + S + '" style="max-width:320px;margin:auto" font-family="Arial" role="img" aria-label="Hodógrafa">' + s + '</svg>';
    $('h-note').textContent = ' ' + hh(i) + ' m, ' + SL[k].toLowerCase() + ', ' + fmt(q.n, 0) + ' h comuns às três fontes.' + (i === 'P0_LiDAR' ? ' A direção do P0 tem desvio de cerca de 20° em relação aos dois modelos (ver capítulo 7).' : '');
  }
  function drawDTable(i, h) {
    var w = '<table class="data"><thead><tr><th>Estação</th><th class="l">Meses</th><th>n (h)</th><th>Obs: amplitude, hora</th><th>EXP03</th><th>ERA5</th><th>Erro da forma: EXP03</th><th>ERA5</th></tr></thead><tbody>', k = 0;
    ['DJF', 'MAM', 'JJA', 'SON'].forEach(function (g) {
      var s = 'comum_era5', o = one(CY, { instrument: i, group: g, height_m: h, sample: s, source: 'obs' }); if (!o) { s = 'exp03_todas_horas'; o = one(CY, { instrument: i, group: g, height_m: h, sample: s, source: 'obs' }); }
      if (!o) return; k++;
      var x = one(CY, { instrument: i, group: g, height_m: h, sample: s, source: 'EXP03' }), e = one(CY, { instrument: i, group: g, height_m: h, sample: s, source: 'ERA5' });
      function sh(q) { return q ? Math.sqrt(Math.max(0, q.curve_rmse * q.curve_rmse - Math.pow(q.mean - o.mean, 2))) : null; }
      function a(q) { return q ? fmt(q.amplitude, 1) + ' m/s, ' + q.peak_hour + 'h' : '—'; }
      var sx = sh(x), se = sh(e);
      w += '<tr><td>' + SL[g] + '</td><td class="l">' + monthsOf(o.months) + '</td><td>' + fmt(o.n, 0) + '</td><td>' + a(o) + '</td><td>' + a(x) + '</td><td>' + a(e) + '</td><td class="' + (se !== null && sx < se ? 'win' : '') + '">' + fmt(sx) + '</td><td class="' + (se !== null && se < sx ? 'win' : '') + '">' + fmt(se) + '</td></tr>';
    });
    $('d-table').innerHTML = k ? w + '</tbody></table>' : '<div class="empty">Sem estação do ano com horas suficientes.</div>';
  }
  var KN = { mar: 'Mar', mar_falso: 'Mar fictício', mar_ficticio: 'Mar fictício', terra: 'Terra' }, KC = { mar: '#c9dcef', mar_ficticio: '#e9a3c6', terra: '#e9e2d0' }, CC = { used: '#B3337A', land: '#A1611C' };
  function initCell() {
    var R = D.rep, GEO = R.geometry, b = GEO.box, W = 560, H = W * (b[3] - b[2]) / (b[1] - b[0]), X = function (o) { return ((o - b[0]) / (b[1] - b[0]) * W).toFixed(1); }, Y = function (a) { return ((b[3] - a) / (b[3] - b[2]) * H).toFixed(1); };
    var s = GEO.cells.map(function (c) { return '<polygon points="' + c.poly.map(function (p) { return X(p[0]) + ',' + Y(p[1]); }).join(' ') + '" fill="' + KC[c.kind] + '" stroke="#fff" stroke-width="1" data-tip="Célula ' + c.id + ': ' + KN[c.kind].toLowerCase() + ' no modelo; ' + fmt(100 * c.fw, 0) + ' % de água na base de 1 km"/>'; }).join('');
    s += '<g fill="none" stroke="#1950A6" stroke-width="1.6" pointer-events="none"><path d="' + coast(GEO, X, Y) + '"/></g>';
    [['P0', -2.694107, -42.554807, 9, -8], ['P1', -2.724877, -42.575182, 9, 16]].forEach(function (q) { s += '<circle cx="' + X(q[2]) + '" cy="' + Y(q[1]) + '" r="5" fill="#1a1a1a" stroke="#fff" stroke-width="2" pointer-events="none"/><text x="' + (+X(q[2]) + q[3]) + '" y="' + (+Y(q[1]) + q[4]) + '" font-size="14" font-weight="700" stroke="#fff" stroke-width="4" paint-order="stroke">' + q[0] + '</text>'; });
    var km = 10 / 111.1 / (b[1] - b[0]) * W; s += '<path d="M14 ' + (H - 14) + 'h' + km.toFixed(1) + '" stroke="#1a1a1a" stroke-width="2"/><text x="14" y="' + (H - 20) + '" font-size="12" stroke="#fff" stroke-width="3" paint-order="stroke">10 km</text>';
    $('m-local').innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H.toFixed(0) + '" font-family="Arial" role="img" aria-label="Células da malha em volta do P0 e do P1, por tipo de superfície">' + s + '</svg>';
    plot('c-clock', [['P1_LiDAR', 'P1 (52 dias)', '#1a1a1a', 'solid'], ['P0_LiDAR', 'P0 (1 dia)', '#883007', 'dash']].map(function (q) { var k = R.clock[q[0]]; return { name: q[1], x: k[0], y: k[1], mode: 'lines', line: { color: q[2], width: 2.2, dash: q[3] }, hovertemplate: '%{y:.2f}' }; }),
      { xaxis: with_(yt('horas somadas ao relógio do arquivo'), { dtick: 1, range: [-2, 6] }), yaxis: with_(yt('correlação da pressão'), { range: [-.4, 1] }),
        shapes: [{ type: 'line', x0: 3, x1: 3, y0: 0, y1: 1, yref: 'paper', line: { color: '#6b6b6b', width: 1, dash: 'dot' } }], annotations: [{ x: 3, y: .06, yref: 'paper', text: '+3 h', showarrow: false, xanchor: 'left', xshift: 4, font: { size: 11 } }] });
    seg($('k-site'), [['P1_SODAR', 'P1'], ['P0_LiDAR', 'P0']], 'P1_SODAR', drawCell); drawCell('P1_SODAR');
  }
  function coast(g, X, Y) { // outline of the 1 km water pixels: keep the edges that belong to one pixel only
    var set = {}, d = g.dy, out = ''; g.water.forEach(function (r) { var n = Math.round((r[1] - r[0]) / d); for (var i = 0; i < n; i++) set[Math.round((r[0] + (i + .5) * d) / d) + '_' + Math.round(r[2] / d)] = [r[0] + i * d, r[2] - d / 2]; });
    Object.keys(set).forEach(function (k) { var q = k.split('_').map(Number), p = set[k], a = X(p[0]), b2 = X(p[0] + d), y0 = Y(p[1]), y1 = Y(p[1] + d);
      if (!set[(q[0] - 1) + '_' + q[1]] && p[0] - d > g.box[0]) out += 'M' + a + ' ' + y0 + 'L' + a + ' ' + y1; if (!set[(q[0] + 1) + '_' + q[1]] && p[0] + 2 * d < g.box[1]) out += 'M' + b2 + ' ' + y0 + 'L' + b2 + ' ' + y1;
      if (!set[q[0] + '_' + (q[1] - 1)] && p[1] - d > g.box[2]) out += 'M' + a + ' ' + y0 + 'L' + b2 + ' ' + y0; if (!set[q[0] + '_' + (q[1] + 1)] && p[1] + 2 * d < g.box[3]) out += 'M' + a + ' ' + y1 + 'L' + b2 + ' ' + y1; });
    return out;
  }
  function drawCell(i) {
    var R = D.rep, g = i === 'P0_LiDAR' ? 'independentes' : 'independentes', S = R.scores.filter(function (r) { return r.instrument === i && r.group === g; }), x = S.filter(function (r) { return r.source === 'EXP03'; });
    x.sort(function (a, b) { return a.distance_km - b.distance_km; });
    var used = x.filter(function (r) { return r.reference; })[0], land = x.filter(function (r) { return r.kind === 'terra'; })[0], sea = x.filter(function (r) { return r.kind === 'mar'; })[0], e = S.filter(function (r) { return r.source === 'ERA5'; })[0];
    var h = []; for (var j = 0; j < 24; j++) h.push(j);
    var L = [['obs', -1, 'obs', NAME.obs, { color: C.OBS, width: 3 }], ['EXP03', used.cell, '', 'EXP03, célula usada (mar fictício)', { color: CC.used, width: 2.2 }], ['EXP03', land.cell, '', 'EXP03, terra mais próxima', { color: CC.land, width: 2.2, dash: 'dot' }], ['ERA5', -1, '', 'ERA5', { color: C.ERA5, width: 2, dash: 'dash' }]];
    plot('c-cellcyc', L.map(function (q) { return { name: q[3], x: h, y: R.cycles[i + '|' + g + '|' + q[0] + '|' + q[1]], mode: 'lines', line: q[4], hovertemplate: '%{y:.1f} m/s' }; }), { xaxis: with_(yt('hora local'), { dtick: 3 }), yaxis: yt('m/s a 100 m') });
    plot('c-alpha', L.slice(0, 3).filter(function (q) { return R.shear[i + '|' + q[0] + '|' + q[1]]; }).map(function (q) { return { name: q[3], x: h, y: R.shear[i + '|' + q[0] + '|' + q[1]], mode: 'lines', line: q[4], hovertemplate: '%{y:.2f}' }; }), { xaxis: with_(yt('hora local'), { dtick: 3 }), yaxis: with_(yt('α (50–150 m)'), { zeroline: true, zerolinecolor: '#b5b5b5' }) });
    function row(r, n) { return '<tr><td>' + n + '</td><td>' + (r.distance_km === null ? '—' : fmt(r.distance_km, 1)) + '</td><td>' + fmt(r.bias, 2, 1) + '</td><td>' + fmt(r.wpd_rel_bias_pct, 0, 1) + ' %</td><td>' + fmt(r.rmse) + '</td><td>' + fmt(r.r) + '</td><td>' + fmt(r.amp_model, 1) + '</td><td>' + fmt(r.cycle_r, 2) + '</td><td>' + (r.skill_vs_reference === null ? 'referência' : fmt(r.skill_vs_reference, 2, 1) + ' [' + fmt(r.skill_ref_lo, 2, 1) + '; ' + fmt(r.skill_ref_hi, 2, 1) + ']') + '</td></tr>'; }
    $('k-table').innerHTML = '<table class="data"><thead><tr><th>Célula</th><th>km</th><th>Viés (m/s)</th><th>Viés de WPD</th><th>RMSE</th><th>r</th><th>Amplitude diurna</th><th>r do ciclo</th><th>Skill sobre a célula usada [IC 95 %]</th></tr></thead><tbody>' + row(used, 'Usada até agora (mar fictício)') + x.filter(function (r) { return r.kind === 'terra'; }).slice(0, 3).map(function (r, n) { return row(r, 'Terra, ' + (n + 1) + 'ª mais próxima'); }).join('') + (sea ? row(sea, 'Mar real mais próximo') : '') + (e ? row(e, 'ERA5') : '') + '</tbody></table>';
    $('k-note').textContent = fmt(used.n, 0) + ' h, fora dos meses da seleção. Amplitude medida: ' + fmt(used.amp_obs, 1) + ' m/s.';
  }

  // ---------- 5. added value ----------
  function initGain() {
    var n = ORDER.map(function (i) { return PN[i]; }), Q = function (i, s, g) { return one(SC, { instrument: i, group: g || 'todos', height_m: hh(i), sample: 'comum_era5', source: s }); };
    var X = [[], []], bi = [], va = [];
    ORDER.forEach(function (i) { ['ERA5', 'EXP03'].forEach(function (s) { var q = Q(i, s); X[0].push(PN[i].replace(' · ', '<br>')); X[1].push(s); bi.push(q.bias * q.bias); va.push(q.crmse * q.crmse); }); });
    plot('c-mse', [{ type: 'bar', name: 'Viés²', x: X, y: bi, marker: { color: '#883007' } }, { type: 'bar', name: 'Variação (erro sem viés)²', x: X, y: va, marker: { color: '#B89035' } }].map(function (t) { t.hovertemplate = '%{y:.2f} m²/s²'; t.marker.line = { color: '#fff', width: 2 }; return t; }),
      { barmode: 'stack', bargap: .3, yaxis: yt('m²/s²'), margin: { l: 48, r: 8, t: 40, b: 64 } });
    var I = instruments().filter(function (i) { var q = Q(i, 'EXP03'); return q && q.skill_vs_era5 !== null; }).reverse(), y = I.map(instName);
    function sk(k, nme, fill, off) { return { name: nme, mode: 'markers', y: I.map(function (_, j) { return j + off; }), x: I.map(function (i) { return Q(i, 'EXP03')[k]; }), customdata: y, hovertemplate: '%{customdata}: %{x:.2f}<extra>' + nme + '</extra>',
      error_x: { type: 'data', symmetric: false, thickness: 1, width: 0, color: '#1a1a1a', array: I.map(function (i) { var q = Q(i, 'EXP03'); return q[k + '_hi'] - q[k]; }), arrayminus: I.map(function (i) { var q = Q(i, 'EXP03'); return q[k] - q[k + '_lo']; }) },
      marker: { size: 8, color: fill ? C.EXP03 : '#fff', line: { color: C.EXP03, width: 1.8 } } }; }
    plot('c-skill', [sk('skill_vs_era5', 'Erro total', true, .16), sk('skill_centred', 'Sem o viés médio', false, -.16)], { hovermode: 'closest', xaxis: with_(yt('skill sobre o ERA5'), { zeroline: true, zerolinecolor: '#1a1a1a', zerolinewidth: 1 }), yaxis: { tickvals: I.map(function (_, j) { return j; }), ticktext: y, tickfont: { size: 10 } }, margin: { l: 150, r: 12, t: 40, b: 40 } });
    options($('g-inst'), instruments().filter(function (i) { return Object.keys(G.validation[i].scale).length; }).map(function (i) { return [i, instName(i)]; }), 'LPI_LiDAR');
    $('g-inst').onchange = drawGain; drawGain();
    var R = instruments().filter(function (i) { return G.validation[i].rival; });
    $('c-rival').innerHTML = R.length ? '<table class="data"><thead><tr><th>Local</th><th>Meses</th><th>EXP03 original</th><th>ERA5 original</th><th>EXP03 corrigida</th><th>ERA5 corrigido</th><th class="l">Menor RMSE com correção</th></tr></thead><tbody>' + R.map(function (i) {
      var r = G.validation[i].rival, a = r.EXP03.raw.rmse, b = r.ERA5.raw.rmse, c = r.EXP03.corrected.rmse, e = r.ERA5.corrected.rmse, df = Math.abs(c - e) / Math.min(c, e);
      function w(x, z) { return '<td class="' + (x < z ? 'win' : '') + '">' + fmt(x) + '</td>'; }
      return '<tr><td>' + esc(instName(i)) + '</td><td>' + r.months.length + '</td>' + w(a, b) + w(b, a) + w(c, e) + w(e, c) + '<td class="l">' + (df < .03 ? 'Empate (menos de 3 %)' : c < e ? 'EXP03' : 'ERA5') + '</td></tr>'; }).join('') + '</tbody></table>' : '<div class="empty">Exige três meses ou mais de horas comuns.</div>';
  }
  function drawGain() {
    var i = $('g-inst').value, V = G.validation[i], ks = Object.keys(V.scale).map(Number).sort(function (a, b) { return a - b; }), nm = function (k) { return k < 24 ? k + ' h' : k / 24 + (k === 24 ? ' dia' : ' dias'); };
    plot('c-scale', ['ERA5', 'EXP03'].map(function (c) { return tr(c, ks.map(nm), ks.map(function (k) { return V.scale[k][c].crmse; }), { mode: 'lines+markers', marker: { size: 7 }, customdata: ks.map(function (k) { return V.scale[k][c].r; }), hovertemplate: '%{y:.2f} m/s, r = %{customdata:.2f}' }); }),
      { xaxis: with_(yt('janela de média'), { type: 'category' }), yaxis: with_(yt('RMSE sem viés (m/s)'), { rangemode: 'tozero' }) });
    var S = V.spectrum;
    plot('c-spec', S ? ['obs', 'ERA5', 'EXP03'].map(function (c) { return tr(c, S.period_h, S.fS[c], { hovertemplate: '%{y:.2f} m²/s²' }); }) : [], { xaxis: with_(yt('período (horas)'), { type: 'log', autorange: 'reversed', tickvals: [3, 6, 12, 24, 48, 120, 240] }), yaxis: with_(yt('f·S (m²/s²)'), { type: 'log', dtick: 1, tickformat: '~g' }) }, 'Sem trechos contínuos de 10 dias nas três fontes.');
    var m = V.monthly.common, mm = m.months;
    plot('c-mskill', mm.length ? ['ERA5', 'EXP03'].map(function (c) { return tr(c, mm.map(ml), m.stats[c].map(function (s) { return s.rmse; }), { mode: 'markers', marker: c === 'ERA5' ? { size: 10, color: '#fff', line: { color: '#6b6b6b', width: 2 } } : { size: 10, color: C.EXP03 } }); }) : [],
      { xaxis: { type: 'category', categoryorder: 'array', categoryarray: G.months.map(ml), range: [-.5, G.months.length - .5], tickvals: G.months.map(ml), tickangle: -60, tickfont: { size: 10 } }, yaxis: with_(yt('RMSE (m/s)'), { rangemode: 'tozero' }) }, 'Sem mês com ERA5 e observação.');
  }

  // ---------- 6. resource ----------
  function initResource() {
    plot('c-wpd', ['obs', 'EXP03', 'ERA5'].map(function (c) { return { type: 'bar', name: NAME[c], x: ORDER.map(function (i) { return PN[i]; }), y: ORDER.map(function (i) { return G.validation[i].dist.common[c].wpd; }), marker: { color: col(c), line: { color: '#fff', width: 2 } }, hovertemplate: '%{y:.0f} W/m²', text: ORDER.map(function (i) { return fmt(G.validation[i].dist.common[c].wpd, 0); }), textposition: 'outside', textfont: { size: 10 }, cliponaxis: false }; }), { barmode: 'group', bargap: .3, yaxis: yt('W/m²') });
    var V = G.validation.LPI_LiDAR.monthly, a = V.exp03, b = V.common;
    plot('c-cf', [tr('obs', a.months.map(ml), a.cf.obs), tr('EXP03', a.months.map(ml), a.cf.EXP03), tr('ERA5', b.months.map(ml), b.cf.ERA5, { mode: 'lines+markers', marker: { size: 5, color: C.ERA5 } })].map(function (t) { t.y = t.y.map(function (v) { return 100 * v; }); t.hovertemplate = '%{y:.0f} %'; return t; }),
      { xaxis: { type: 'category', categoryorder: 'array', categoryarray: a.months.map(ml), tickangle: -60, tickfont: { size: 10 } }, yaxis: with_(yt('fator de capacidade (%)'), { range: [0, 100] }) });
    var K = Object.keys(G.sites).sort(function (x, y) { return G.sites[y].season.ano.wpd - G.sites[x].season.ano.wpd; });
    $('r-table').innerHTML = '<table class="data"><thead><tr><th>Ponto</th><th class="l">Célula</th><th>Média 100 m (m/s)</th><th>P10–P90 (m/s)</th><th>Weibull k / A</th><th>WPD (W/m²)</th><th>FC ideal 150 m (%)</th><th class="l">Estação mais forte</th></tr></thead><tbody>' + K.map(function (k) { var q = G.sites[k], s = q.season.ano, best = ['DJF', 'MAM', 'JJA', 'SON'].sort(function (x, y) { return q.season[y].wpd - q.season[x].wpd; })[0];
      return '<tr><td>' + esc(sname(k)) + '</td><td class="l">' + (k === 'P0' ? 'mar fictício' : q.surface === 'ocean' ? 'oceânica' : 'terrestre') + '</td><td>' + fmt(s.mean, 1) + '</td><td>' + fmt(s.p10, 1) + '–' + fmt(s.p90, 1) + '</td><td>' + fmt(s.k, 1) + ' / ' + fmt(s.A, 1) + '</td><td>' + fmt(s.wpd, 0) + '</td><td>' + fmt(100 * s.cf150, 0) + '</td><td class="l">' + SL[best] + ' (' + fmt(q.season[best].wpd, 0) + ' W/m²)</td></tr>'; }).join('') + '</tbody></table>';
    var vs = [], ps = []; Object.keys(D.maps).forEach(function (k) { var q = k.split('|'); if (!vs.some(function (x) { return x[0] === q[0]; })) vs.push([q[0], D.maps[k].label]); if (ps.indexOf(q[1]) < 0) ps.push(q[1]); });
    options($('p-var'), vs, 'wpd'); options($('p-per'), ps.map(function (p) { return [p, p === 'ano' ? 'Ano (meses com peso igual)' : SL[p]]; }), 'ano');
    $('p-var').onchange = $('p-per').onchange = $('p-fict').onchange = drawMaps; drawMaps();
    seg($('l-site'), [['LPI', 'Porto-Ilha'], ['P0', 'P0']], 'LPI', drawClim); drawClim('LPI');
  }
  function drawMaps() {
    var v = $('p-var').value, p = $('p-per').value, k = v + '|' + p + '|', A = D.maps[k + 'EXP03'];
    [['m-x', 'EXP03'], ['m-e', 'ERA5'], ['m-d', 'DIF']].forEach(function (q) { var m = D.maps[k + q[1]], e = m.extent;
      function im(src) { return '<image href="' + src + '" x="' + px(e[0]) + '" y="' + py(e[3]) + '" width="' + (px(e[1]) - px(e[0])) + '" height="' + (py(e[2]) - py(e[3])) + '" preserveAspectRatio="none"/>'; }
      var mk = ['P0', 'LPI', 'ANM'].map(function (s) { var c = G.sites[s]; return '<circle cx="' + px(c.lon) + '" cy="' + py(c.lat) + '" r="4" fill="#fff" stroke="#1a1a1a" stroke-width="1.4"/><text ' + lab(s, px(c.lon), py(c.lat), 7) + ' font-size="12" stroke="#fff" stroke-width="3" paint-order="stroke">' + sname(s) + '</text>'; }).join('');
      $(q[0]).innerHTML = mapSvg(mk, im(m.src) + ($('p-fict').checked && q[1] === 'EXP03' ? im(A.src.replace(/[^\/]+$/, 'mar_ficticio.png')) : ''), m.label + ', ' + (q[1] === 'DIF' ? 'EXP03 menos ERA5' : q[1])); });
    function bar(el, m) { var dg = Math.abs(m.vmax) < 5 ? 2 : Math.abs(m.vmax) < 50 ? 1 : 0; $(el).innerHTML = '<span>' + fmt(m.vmin, dg) + '</span><span class="bar" style="background:linear-gradient(90deg,' + m.stops.join(',') + ')"></span><span>' + fmt(m.vmax, dg) + ' ' + esc(m.unit) + '</span>'; }
    bar('p-bar', A); bar('p-bard', D.maps[k + 'DIF']);
    var R = D.bands.filter(function (r) { return r.period === p; }), f = v === 'const' ? 'speed' : v, dg = f === 'wpd' || f === 'cf' ? 0 : 1, sec = [], bd = [];
    R.forEach(function (r) { if (sec.indexOf(r.sector) < 0) sec.push(r.sector); if (bd.indexOf(r.band_km) < 0) bd.push(r.band_km); });
    $('p-bands').innerHTML = '<table class="data"><thead><tr><th>' + { wpd: 'WPD (W/m²)', speed: 'Velocidade (m/s)', cf: 'FC ideal (%)', amp: 'Amplitude diurna (m/s)' }[f] + '</th>' + bd.map(function (b) { return '<th>' + b + ' km da costa</th>'; }).join('') + '</tr></thead><tbody>' + sec.map(function (q) { return '<tr><td>' + esc(q) + '</td>' + bd.map(function (b) { var r = one(R, { sector: q, band_km: b }); return '<td>' + (r ? fmt(r[f + '_exp03'], dg) + ' / ' + fmt(r[f + '_era5'], dg) : '—') + '</td>'; }).join('') + '</tr>'; }).join('') + '</tbody></table>';
  }
  function drawClim(s) {
    var M = G.months, x = M.map(ml), c = D.clim[s], g = function (j) { return M.map(function (m) { return c[+m.slice(5) - 1][j]; }); }, q = G.sites[s].monthly;
    plot('c-clim', [{ x: x, y: g(1), mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' }, { name: 'ERA5 ' + D.clim.years + ' (P10–P90)', x: x, y: g(2), mode: 'lines', line: { width: 0 }, fill: 'tonexty', fillcolor: 'rgba(140,140,140,.25)', hoverinfo: 'skip' },
      tr('ERA5', x, q.era, { mode: 'lines+markers', marker: { size: 5, color: C.ERA5 } }), tr('EXP03', x, q.v)], { yaxis: with_(yt('m/s a 100 m'), { rangemode: 'tozero' }), xaxis: { tickangle: -60, tickfont: { size: 10 } } });
  }

  // ---------- navigation and start ----------
  function initNav() {
    var L = Array.prototype.slice.call(document.querySelectorAll('#chapter-nav a')), S = L.map(function (a) { return document.querySelector(a.getAttribute('href')); });
    var bar = $('chapter-nav'), last = -1;
    function on() { var y = window.scrollY + window.innerHeight * .3, c = 0; S.forEach(function (s, i) { if (s.offsetTop <= y) c = i; }); L.forEach(function (a, i) { a.classList.toggle('active', i === c); });
      if (c !== last) { last = c; bar.scrollLeft = L[c].parentNode.offsetLeft - bar.offsetLeft - 12; }
      $('read-progress').style.width = 100 * window.scrollY / Math.max(1, document.documentElement.scrollHeight - window.innerHeight) + '%'; }
    window.addEventListener('scroll', on, { passive: true }); on();
  }
  [initNav, initSim, initExplore, initValid, drawLit, initDiurnal, initGain, initResource].forEach(function (f) { try { f(); } catch (e) { console.error('[meq07] ' + f.name, e); } });
})();
