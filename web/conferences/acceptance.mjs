function hasCounts(row) {
 return Number.isInteger(row?.accepted) && Number.isInteger(row?.submitted) && row.submitted > 0;
}

function percentage(row) {
 if (hasCounts(row)) return Math.round(row.accepted * 1000 / row.submitted) / 10;
 return row?.rate ?? null;
}

function label(row) {
 const rate = percentage(row);
 if (rate === null) return '录用率待核实';
 return (row.approximate && !hasCounts(row) ? '约 ' : '') + rate + '%';
}

function escapeText(value) {
 return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
}

function detailHTML({year, row}) {
 const count = key => Number.isInteger(row?.[key]) ? row[key].toLocaleString('zh-CN') + ' 篇' : '未核实';
 const parts = ['投稿 ' + count('submitted'), '录用 ' + count('accepted')];
 if (hasCounts(row)) {
  parts.push('按篇数计算');
  if (row.rate != null && Math.abs(row.accepted * 100 / row.submitted - row.rate) >
      0.5 * 10 ** -(String(row.rate).split('.')[1]?.length || 0) + 1e-8) {
   parts.push('官方公布 ' + row.rate + '%');
  }
 }
 const link = row?.source?.startsWith('https://') ? '<a href="' + escapeText(row.source) + '" target="_blank" rel="noopener">' + escapeText(row.sourceLabel || '官方来源') + ' ↗</a>' : '';
 const submittedLink = row?.submittedSource?.startsWith('https://') ? '<a href="' + escapeText(row.submittedSource) + '" target="_blank" rel="noopener">投稿数来源 ↗</a>' : '';
 const note = row?.note ? '<span class="trend-note">' + escapeText(row.note) + '</span>' : '';
 return '<div class="trend-detail" aria-live="polite"><strong>' + year + ' · ' + label(row) +
  '</strong><span>主会</span><span class="trend-counts">' + parts.join(' · ') + '</span>' + note + link + submittedLink + '</div>';
}

export function trendHTML(id, records, activeYear, years, batchPending=false, feedback='') {
 const slots = years.map(year => ({year, row: records.find(row => row.year === year)}));
 if (!slots.length) return '';
 const known = slots.filter(slot => percentage(slot.row) !== null);
 const selected = slots.find(slot => slot.year === activeYear) || known.at(-1) || slots.at(-1);
 const title = '<div class="trend-heading"><h3>近五届录用率</h3><button type="button" class="source-link" data-refresh-rates="' + escapeText(id) +
  '"' + (batchPending ? ' disabled' : '') + '>' + (batchPending ? '正在更新近五届…' : '更新近五届') + '</button></div>';
 const rates = known.map(slot => percentage(slot.row));
 const bottom = Math.max(0, Math.floor((Math.min(...rates) - 2) / 5) * 5);
 const top = Math.max(bottom + 10, Math.ceil((Math.max(...rates) + 2) / 5) * 5);
 let previous, lines = '', marks = '', buttons = '';
 slots.forEach(({year, row}, index) => {
  const x = 30 + 60 * index;
  const rate = percentage(row);
  if (rate !== null && known.length > 1) {
   const height = 62 - (rate - bottom) * 42 / (top - bottom);
   if (previous) lines += '<line x1="' + previous.x + '" y1="' + previous.y + '" x2="' + x + '" y2="' + height + '"/>';
   marks += '<circle cx="' + x + '" cy="' + height + '" r="' + (year === selected.year ? 4.5 : 3) + '"/><text x="' + x + '" y="' + (height - 9) + '">' + label(row) + '</text>';
   previous = {x, y:height};
  } else {
   previous = null;
   marks += '<text class="trend-gap" x="' + x + '" y="49">—</text>';
  }
  buttons += '<button type="button" data-stat-year="' + year + '" title="查看并更新该届录用率" aria-label="查看并更新 ' + year + ' 届，' + label(row) + '" aria-pressed="' + (year === selected.year) + '">' + year + '</button>';
 });
 const plot = known.length > 1 ? '<svg viewBox="0 0 300 73" aria-hidden="true"><path d="M12 64H288"/>' + lines + marks + '</svg>' : '';
 return title + (!known.length ? '<p>暂无已核实的主会录用率</p>' : '') + '<div class="trend-plot">' + plot + '<div class="trend-years">' + buttons + '</div></div>' + detailHTML(selected) +
  (feedback ? '<p class="trend-feedback" role="status">' + escapeText(feedback) + '</p>' : '');
}
