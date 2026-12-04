import test from 'node:test';import assert from 'node:assert/strict';
import * as R from '../web/conferences/logic.mjs';import fs from 'node:fs';
const seed=JSON.parse(fs.readFileSync(new URL('./fixtures/conference-seed.json',import.meta.url)));const now=Date.parse('2026-10-28T10:00:00Z');
const e=(year,a,p)=>({year,announcement:'cfp',entryKey:a?'abstract':'paper',abstract:a,paper:p,paperAudience:a?'registered':'all'});
const old=e(2027,'2026-11-10T23:59:00-12:00','2026-11-16T23:59:00-12:00');
const next=e(2028,'2027-11-10T23:59:00-12:00','2027-11-16T23:59:00-12:00');
const series={id:'cvpr',name:'CVPR',editions:[old,next]};
test('nearest viable edition remains when next CFP appears',()=>assert.equal(R.chooseEdition(series,now).year,2027));
test('switch to next CFP after first-submission closes',()=>assert.equal(R.chooseEdition(series,Date.parse('2026-11-12')).year,2028));
test('meeting-only next edition never replaces old CFP',()=>assert.equal(R.chooseEdition({...series,editions:[old,{year:2028,announcement:'meeting'}]},Date.parse('2027-01-01')).year,2027));
test('later CFP without dates is selected only after old entry closes',()=>{const s={...series,editions:[old,{year:2028,announcement:'cfp',entryKey:null}]};assert.equal(R.chooseEdition(s,now).year,2027);assert.equal(R.chooseEdition(s,Date.parse('2027-01-01')).year,2028)});
test('mandatory abstract cutoff creates followup, excluded from default hero',()=>{const t=Date.parse('2026-11-12'),c={...old,id:'cvpr',name:'CVPR'};assert.equal(R.phase(c,t),'followup');assert.equal(R.hero([c],null,t),null);assert.equal(R.hero([c],'cvpr',t).id,'cvpr');assert.equal(R.nextNode(c,t).audience,'registered')});
test('RSS invited full paper not a first-submission opportunity',()=>{const rss=R.selected(seed.series.find(x=>x.id==='rss'),Date.parse('2027-01-01'));assert.equal(R.nextNode(rss,Date.parse('2027-01-01')).audience,'invited');assert.equal(R.hero([rss],null,Date.parse('2027-01-01')),null)});
test('closed sort by most recent first-submission deadline, not name',()=>{const t=Date.parse('2027-01-01');const list=[{...old,id:'a',name:'A',abstract:'2026-01-01T00:00:00Z',paper:'2026-01-02T00:00:00Z'},{...old,id:'z',name:'Z'}];assert.equal(list.sort((a,b)=>R.compare(a,b,null,t))[0].id,'z')});
test('focus follows series to new edition',()=>{const c=R.selected(series,Date.parse('2027-01-01'));assert.equal(R.hero([c],'cvpr',Date.parse('2027-01-01')).year,2028)});
test('date-only enters uncertain window then closes after all timezones',()=>{const c={entryKey:'paper',paperDay:'2027-03-01'};assert.equal(R.phase(c,Date.parse('2027-02-28T09:00Z')),'upcoming');assert.equal(R.phase(c,Date.parse('2027-03-01T12:00Z')),'uncertain');assert.equal(R.phase(c,Date.parse('2027-03-02T12:01Z')),'closed')});
test('CoRL keeps verified 2026 over unverified placeholder 2027',()=>assert.equal(R.selected(seed.series.find(x=>x.id==='corl'),now).year,2026));
test('all dates elapsed means no automatic hero, focus still works',()=>{const list=seed.series.map(s=>R.selected(s,Date.parse('2030-01-01')));assert.equal(R.hero(list,null,Date.parse('2030-01-01')),null);assert.equal(R.hero(list,'icra',Date.parse('2030-01-01')).id,'icra')});

import {trendHTML} from '../web/conferences/acceptance.mjs';
const annual=[2022,2023,2024,2025,2026], biennial=[2018,2020,2022,2024,2026];
test('recent acceptance trends keep edition gaps, link points and avoid inferring missing rates', () => {
 const row = {year:2022, submitted:100, accepted:24, rate:null, source:'https://example.org/stats'};
 const rows = [row,{...row, year:2026}];
 const chart = trendHTML('eccv',rows,2022,biennial);
 assert.doesNotMatch(chart,/<line /);
 assert.match(chart,/2022 · 24%/);
 assert.match(chart,/按篇数计算/);
 assert.match(trendHTML('eccv',[row,{...row,year:2024}],2024,biennial),/<line /);
 assert.doesNotMatch(trendHTML('rss',[row],null,annual),/<svg/);
 assert.match(trendHTML('rss',[],null,annual),/暂无已核实/);
});

test('year detail prefers exact counts and exposes discrepancies without inventing missing counts', () => {
 const rows = [{year:2025,submitted:594,accepted:163,rate:28.4,source:'https://roboticsfoundation.org/conferences/'},
               {year:2026,submitted:600,accepted:null,rate:null}];
 const chart = trendHTML('rss',rows,2025,annual);
 for (const expected of ['2025 · 27.4%', '投稿 594 篇', '录用 163 篇', '官方公布 28.4%', 'data-refresh-rates="rss"']) assert.ok(chart.includes(expected));
 assert.equal((chart.match(/data-stat-year=/g)||[]).length,5);
 const partial = trendHTML('rss',rows,2026,annual);
 assert.match(partial,/2026 · 录用率待核实/);
 assert.match(partial,/投稿 600 篇 · 录用 未核实/);
 assert.match(trendHTML('rss',rows,2023,annual),/投稿 未核实 · 录用 未核实/);
});

test('bulk update stays available when any edition is selected', () => {
 const historical = trendHTML('corl',[],2023,annual,false,'已读取 1 个来源 <test>');
 assert.match(historical,/data-refresh-rates="corl">更新近五届/);
 assert.match(historical,/aria-label="查看并更新 2023 届/);
 assert.match(historical,/role="status">已读取 1 个来源 &lt;test&gt;/);
 assert.match(trendHTML('corl',[],2023,annual,true),/data-refresh-rates="corl" disabled/);
});
