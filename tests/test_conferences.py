import copy
import tempfile
import unittest
from pathlib import Path
from datetime import datetime
from unittest.mock import patch
from paperpilot import conferences as c, conference_update as update, conference_sources as sources, conference_ratings as ratings, store, workspace


def catalog():
    return {'schemaVersion':2,'revision':9,'updates':[], 'series':[{'id':'test','name':'Test','rank':'A','group':'机器人','topics':'学习','editions':[
        {'year':2027,'announcement':'cfp','entryKey':'abstract','paperAudience':'registered',
         'abstract':'2026-11-01T23:59:00-12:00','paper':'2026-11-08T23:59:00-12:00',
         'abstractDay':None,'paperDay':None,'verification':'verified','source':'https://example.org/cfp',
         'evidence':'official dates','checked':'2026-10-28','zone':'Etc/GMT+12','zoneLabel':'AoE'}]}]}


def extraction():
    text = ('Test 2027 Call for Papers. Mandatory abstract registration November 1, 2026. '
            'Full paper November 8, 2026, only registered authors. All deadlines 23:59 Anywhere on Earth.')
    pages = [{'id':'1','url':'https://example.org/cfp','text':text}]
    row = copy.deepcopy(catalog()['series'][0]['editions'][0])
    for k in ('verification','source','checked'): row.pop(k)
    row['note']=''
    row['proofs']=[{'field':f,'source':'1','quote':q} for f,q in (
        ('edition','Test 2027 Call for Papers.'),('rules','Mandatory abstract registration November 1, 2026.'),
        ('abstract','Mandatory abstract registration November 1, 2026.'),('paper','Full paper November 8, 2026, only registered authors.'),
        ('timezone','All deadlines 23:59 Anywhere on Earth.'))]
    return {'editions':[row],'summary':'核查成功'}, pages


class Conferences(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.scope=store.scope({'directory':Path(self.temp.name)/'first'})
        self.scope.__enter__();store.init()

    def tearDown(self):
        self.scope.__exit__(None,None,None);self.temp.cleanup()

    def test_initial_catalog_has_13_series_but_no_seed_deadlines(self):
        with patch.object(sources,'fetch_page',side_effect=AssertionError('GET must not fetch')):
            result=c.current(force=True)
        self.assertEqual(len(result['catalog']['series']),13)
        self.assertIn('eccv',{s['id'] for s in result['catalog']['series']})
        for series in result['catalog']['series']:
            for edition in series['editions']:
                self.assertIsNone(edition['abstract']);self.assertIsNone(edition['paper'])
                self.assertIsNone(edition['checked'])
        self.assertNotIn('home',result)
        self.assertFalse(result['schedule']['enabled'])

    def test_import_preserves_full_data_without_remote_refresh(self):
        value=catalog();value['updates']=[{'kind':'check','note':'keep history'}]
        self.assertEqual(c.import_catalog(value)['catalog'],value)
        self.assertEqual(c.current(force=True)['catalog'],value)

    def test_parallel_classifications_cover_registry_with_explicit_absence(self):
        result=c.current()['classifications']
        self.assertEqual(set(result['entries']),{s['id'] for s in c.REGISTRY})
        for item in c.REGISTRY:
            self.assertEqual(result['entries'][item['id']]['ccf']['grade'],item['rank'])
        self.assertEqual({ident:row['th']['grade'] for ident,row in result['entries'].items()},
            dict.fromkeys(('cvpr','iccv','icml','neurips','aaai','iclr','eccv','icra','rss','mm'),'A')
            | {'ijcai':'B','iros':'B','corl':'N'})
        self.assertEqual(result['directories']['th']['version'],'2019-08-13')
        self.assertNotIn('test',result['entries'])  # Unknown is not "not listed".

    def test_classifications_do_not_rewrite_imported_history_or_focus(self):
        value=catalog();value['series'][0].update(id='icra',name='ICRA',rank='C')
        value['updates']=[{'kind':'check','summary':'preserve audit'}]
        c.import_catalog(value);c.focus('icra')
        with patch.object(sources,'fetch_page',side_effect=AssertionError('local only')):
            result=c.current(force=True)
        self.assertEqual(result['catalog'],value)
        self.assertEqual(c.saved()['catalog'],value)
        self.assertEqual(result['focus'],'icra')
        self.assertEqual(result['classifications']['entries']['icra']['ccf']['grade'],'B')
        # Importing dates or even forged classification metadata cannot change reviewed grades.
        value['revision']+=1;value['classifications']={'entries':{'icra':{'th':{'grade':'C'}}}}
        self.assertEqual(c.import_catalog(value)['classifications']['entries']['icra']['th']['grade'],'A')

    def test_classification_responses_are_independent_copies(self):
        response=ratings.current()
        response['directories']['th']['version']='changed'
        response['entries']['rss']['th']['grade']='B'
        self.assertEqual(ratings.current()['directories']['th']['version'],'2019-08-13')
        self.assertEqual(ratings.current()['entries']['rss']['th']['grade'],'A')

    def test_rejects_older_versions_missing_history_unsafe_sources(self):
        value=catalog();c.import_catalog(value)
        for mutation in ('older','missing','unsafe','undated'):
            changed=copy.deepcopy(value);changed['revision']+=1
            if mutation=='older':changed['revision']=1
            if mutation=='missing':changed['series'][0]['editions'][0]['year']+=1
            if mutation=='unsafe':changed['series'][0]['editions'][0]['source']='javascript:alert(1)'
            if mutation=='undated':changed['series'][0]['editions'][0]['abstract']=None
            with self.assertRaises(ValueError):c.import_catalog(changed)
            self.assertEqual(c.saved()['catalog'],value)

    def test_focus_schedule_navigation_account_isolation(self):
        c.import_catalog(catalog());c.focus('test');c.configure(True)
        settings=store.settings();workspace.save({'hidden_modules':['knowledge','conferences']})
        self.assertEqual(store.settings(),settings)
        with store.scope({'directory':Path(self.temp.name)/'second'}):
            store.init()
            self.assertIsNone(c.current()['focus']);self.assertFalse(c.configuration()['enabled'])
            self.assertEqual(workspace.current()['hidden_modules'],[])
        self.assertEqual(c.current()['focus'],'test')
        with self.assertRaises(ValueError):c.focus('unknown')
        self.assertIsNone(c.focus(None)['focus'])

    def test_weekly_slot_and_catchup_only_once_and_not_while_busy(self):
        before=datetime.fromisoformat('2026-11-01T09:59:00+08:00')
        after=datetime.fromisoformat('2026-11-01T10:01:00+08:00')
        self.assertEqual(c.weekly_slot(before).date().isoformat(),'2026-10-25')
        self.assertEqual(c.weekly_slot(after).date().isoformat(),'2026-11-01')
        c.configure(True)
        store.save('job',{'id':'reading','status':'running'})
        with patch('paperpilot.service.job') as job:
            c.tick(after);job.assert_not_called()
        store.save('job',{'id':'reading','status':'completed'})
        with patch('paperpilot.service.job',return_value={'id':'check','kind':'conferences','status':'queued'}) as job:
            c.tick(after);c.tick(after)
            job.assert_called_once()

    def test_official_quotes_required_and_invited_stage_not_new_entry(self):
        value,pages=extraction();series=catalog()['series'][0]
        checked=update.validated_editions(value,pages,series,'2026-10-28')
        self.assertEqual(checked[0]['checked'],'2026-10-28')
        for key in ('quote','date','year','date_year','invited','clock','offset','conference'):
            bad=copy.deepcopy(value);row=bad['editions'][0]
            if key=='quote':row['proofs'][0]['quote']='Test 2099 Call for Papers.'
            if key=='date':row['abstract']='2026-11-02T23:59:00-12:00'
            if key=='year':row['year']=2028
            if key=='date_year':row['abstract']='2025-11-01T23:59:00-12:00'
            if key=='invited':row.update(paperAudience='invited',entryKey='paper')
            if key=='clock':row['abstract']='2026-11-01T13:59:00-12:00'
            if key=='offset':row['abstract']='2026-11-01T23:59:00+00:00'
            if key=='conference':row['proofs'][0]['quote']='2027 Call for Papers.'
            with self.assertRaises(ValueError,msg=key):update.validated_editions(bad,pages,series,'2026-10-28')

    def test_unsubstantiated_time_is_reduced_to_verified_date(self):
        value,pages=extraction()
        value['editions'][0]['proofs']=[p for p in value['editions'][0]['proofs'] if p['field']!='timezone']
        row=update.validated_editions(value,pages,catalog()['series'][0],'2026-10-28')[0]
        self.assertIsNone(row['abstract']);self.assertEqual(row['abstractDay'],'2026-11-01')

    def test_repeated_identical_pages_reuse_extraction(self):
        value,pages=extraction();registry={'id':'test'};series=catalog()['series'][0]
        with patch.object(sources,'collect',return_value=(pages,[])),patch.object(update,'extract',return_value=(value,{})) as model:
            update.check_one(registry,series,{},'2026-10-28');update.check_one(registry,series,{},'2026-11-01')
            model.assert_called_once()

    def test_failure_and_missing_dates_preserve_prior_date_and_checked(self):
        original=catalog();c.import_catalog(original)
        with patch.object(c,'REGISTRY',[{'id':'test','name':'Test'}]),patch.object(update,'check_one',side_effect=ValueError('offline')):
            with self.assertRaises(ValueError):update.run(lambda _:None)
        self.assertEqual(c.saved()['catalog']['series'],original['series'])
        self.assertEqual(c.saved()['catalog']['updates'][0]['checks'][0]['outcome'],'failed')
        row=copy.deepcopy(original['series'][0]['editions'][0]);row.update(abstract=None,entryKey=None,checked='2026-11-01')
        with patch.object(c,'REGISTRY',[{'id':'test','name':'Test'}]),patch.object(update,'check_one',return_value=([row],'未找到摘要截止',[])):
            update.run(lambda _:None)
        self.assertEqual(c.saved()['catalog']['series'],original['series'])

    def test_new_meeting_preserves_old_cfp(self):
        original=catalog();c.import_catalog(original)
        row=copy.deepcopy(original['series'][0]['editions'][0]);row.update(year=2028,announcement='meeting',abstract=None,paper=None,entryKey=None,paperAudience='all',verification='notlisted')
        with patch.object(c,'REGISTRY',[{'id':'test','name':'Test'}]),patch.object(update,'check_one',return_value=([row],'仅公布会期',[])):
            update.run(lambda _:None)
        editions=c.saved()['catalog']['series'][0]['editions']
        self.assertEqual(editions[0],original['series'][0]['editions'][0]);self.assertEqual(len(editions),2)

    def test_official_links_only_and_page_budget(self):
        registry={'sources':['https://example.org/'],'domains':['example.org']}
        series={'editions':[]}
        def page(url,domains):
            return url,'Test 2027 Call for Papers', [('https://evil.test/dates','Dates'),('/2028/dates','Dates 2028'),('/2027/dates','Dates 2027')]
        with patch.object(sources,'fetch_page',side_effect=page) as fetch:
            pages,failures=sources.collect(registry,series)
        self.assertEqual(len(pages),3)
        self.assertTrue(all(call.args[0].startswith('https://example.org/') for call in fetch.call_args_list))
        self.assertFalse(sources.allowed('https://example.org.evil.test/',registry['domains']))
        self.assertFalse(sources.allowed('https://example.org:123/',registry['domains']))

class AcceptanceStatistics(unittest.TestCase):
    def test_short_edition_pdf_quotes_and_bounded_model_repair(self):
        stats = c.conference_acceptance
        quote = '100 authors submitted 80 papers (v.s. cvpr 2019: 60 authors submitted 40 papers). 20 papers in CVPR’22 (25% acceptance rate)'
        page = dict(id='1', url='https://example.org/stats.pdf#page=18', text=quote)
        raw = dict(year=2022, accepted=20, submitted=80, rate=25, source='1',
                   yearQuote='CVPR’22', quote=quote)
        reg = dict(id='cvpr', name='CVPR')
        self.assertEqual(stats.validate_row(raw, [page], '2026-12-04', reg)['submitted'], 80)
        bad = {**raw, 'yearQuote': 'CVPR 2022'}
        with patch.object(stats.providers, 'generate', side_effect=[{'value':{'rows':[bad]}}, {'value':{'rows':[raw]}}]) as model:
            rows, errors = stats.extract_rows(reg, {}, '2026-12-04', [2022], [page])
            self.assertEqual(len(rows), 1)
            self.assertFalse(errors)
            self.assertEqual(model.call_count, 2)
            self.assertIn('repair', model.call_args.args[2][0]['content'])
        with patch.object(stats.providers, 'generate', return_value={'value':{'rows':[bad]}}) as model:
            rows, errors = stats.extract_rows(reg, {}, '2026-12-04', [2022], [page])
            self.assertFalse(rows)
            self.assertTrue(errors)
            self.assertEqual(model.call_count, 2)

    def test_batch_checks_chart_editions_and_continues_after_a_failed_year(self):
        stats = c.conference_acceptance
        for name, expected in [('rss',[2022,2023,2024,2025,2026]),('eccv',[2018,2020,2022,2024,2026]),
                               ('iccv',[2017,2019,2021,2023,2025])]:
            self.assertEqual(stats.recent_years(name,stats.BASE[name],2026),expected)
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            years = c.current()['acceptanceYears']['eccv']
            with patch('paperpilot.service.job',side_effect=lambda kind,action,metadata:action(lambda _:None)), patch.object(stats,'refresh',side_effect=['ok',ValueError('offline'),'ok','ok','ok']) as check:
                result = c.start_acceptance_check('eccv')
                self.assertEqual([call.args[3] for call in check.call_args_list], list(reversed(years)))
                self.assertIn('4/5',result)
                self.assertIn(str(years[-2]),result)
                self.assertIn(f'{years[-2]} 届：核查失败，offline', result)
                self.assertIn(f'{years[-1]} 届：ok', result)

    def test_previous_year_comparison_does_not_reject_current_statistics(self):
        stats = c.conference_acceptance
        reg = dict(id='cvpr', name='CVPR')
        for comparison in ('a 26% increase over 2023', 'compared with 2023', 'up 26% from 2023'):
            quote = f'This year received 100 submissions ({comparison}); 24 were accepted (24%).'
            page = dict(id='1', url='https://example.org/stats', text='CVPR 2024\n' + quote)
            raw = dict(year=2024, submitted=100, accepted=24, rate=24, source='1',
                       yearQuote='CVPR 2024', quote=quote)
            self.assertEqual(stats.validate_row(raw, [page], '2026-12-04', reg)['accepted'], 24)
        # A genuinely different edition in the statistics must still be rejected.
        quote = 'CVPR 2023 received 100 submissions; 24 were accepted (24%).'
        page['text'] = 'CVPR 2024\n' + quote
        raw['quote'] = quote
        with self.assertRaisesRegex(ValueError, '届次不一致'):
            stats.validate_row(raw, [page], '2026-12-04', reg)

    def test_batch_retains_insufficient_evidence_details(self):
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            detail = '已读取 2 个来源；未发现可补入的主会统计，有冲突或证据不足的数据已跳过'
            with patch('paperpilot.service.job', side_effect=lambda kind,action,metadata:action(lambda _:None)), patch.object(c.conference_acceptance, 'refresh', return_value=detail):
                result = c.start_acceptance_check('cvpr')
            self.assertEqual(result.count(detail), 5)

    def test_weekly_refresh_requires_evidence_and_keeps_prior_statistics(self):
        from paperpilot import conference_acceptance as stats
        reg = {'id':'test', 'name':'Test'}
        page = {'id':'1','url':'https://example.org/stats','text':'Test 2026. Out of 100 submissions, 20 were accepted (20%).'}
        raw = dict(year=2026,submitted=100,accepted=20,rate=20,source='1',yearQuote='Test 2026',quote=page['text'])
        response = {'value':{'rows':[raw]}}
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            with patch.object(stats,'collect',return_value=([page],[(page['url'],True)])), patch.object(stats.providers,'generate',return_value=response) as model:
                stats.refresh(reg,{},'2026-12-04')
                stats.refresh(reg,{},'2026-12-05')
                model.assert_called_once()
            before = c.current()['acceptance']['test']
            self.assertEqual(before[0]['accepted'],20)
            with patch.object(stats,'collect',return_value=([],[(page['url'],False)])):
                with self.assertRaisesRegex(ValueError,'未能读取'):
                    stats.refresh(reg,{},'2026-12-06')
            self.assertEqual(c.current()['acceptance']['test'],before)
            for edits in ({'year':2025},{'accepted':200},{'rate':25},{'quote':'unverified'}):
                with self.assertRaises(ValueError):
                    stats.validate_row({**raw,**edits},[page],'2026-12-04',reg)

    def test_only_first_verified_deadline_of_later_edition_triggers(self):
        dated = {'year':2025,'announcement':'cfp','paperDay':'2025-02-01'}
        meeting = {'year':2027,'announcement':'meeting'}
        cfp = {**meeting,'announcement':'cfp','abstractDay':'2026-12-15'}
        self.assertIsNone(update.new_deadline_year([dated],[meeting]))
        self.assertIsNone(update.new_deadline_year([dated],[{**dated,'year':2024}]))
        self.assertEqual(update.new_deadline_year([dated,meeting],[cfp]),2027)
        self.assertIsNone(update.new_deadline_year([dated,cfp],[{**cfp,'paperDay':'2026-12-22'}]))

    def test_rss_published_rate_can_differ_from_verified_counts(self):
        from paperpilot import conference_acceptance as stats
        quote = 'RSS 2025: 594 submissions, 163 accepted, published acceptance 28.4%'
        raw = dict(year=2025, submitted=594, accepted=163, rate=28.4, source='1', quote=quote, yearQuote='RSS 2025')
        row = stats.validate_row(raw,[dict(id='1',url='https://example.org',text=quote)],'2026-12-04',dict(id='rss',name='RSS'))
        self.assertEqual((row['accepted'], row['submitted'], row['rate']), (163,594,28.4))

    def test_manual_check_reuses_same_scope_and_passes_selected_year(self):
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            with self.assertRaises(ValueError):
                c.start_acceptance_check('unknown')
            for invalid in (True,'2023',1999,3000):
                with self.assertRaises(ValueError):
                    c.start_acceptance_check('rss', invalid)
            def queued(kind, action, metadata):
                job = {'kind':kind, 'id':f"{metadata['series_id']}-{metadata['year']}", 'status':'queued', **metadata}
                store.save('job',job)
                return job
            before = c.configuration()
            with patch('paperpilot.service.job', side_effect=queued) as enqueue:
                self.assertEqual(c.start_acceptance_check('rss'), c.start_acceptance_check('rss'))
                c.start_acceptance_check('icml')
                self.assertEqual(c.start_acceptance_check('rss',2023),c.start_acceptance_check('rss',2023))
                self.assertEqual(enqueue.call_count,3)
                action = enqueue.call_args.args[1]
                with patch.object(c.conference_acceptance,'refresh',return_value='已核对') as check:
                    self.assertIn('2023',action(lambda _:None))
                    self.assertEqual(check.call_args.args[3],2023)
            self.assertEqual(c.configuration(),before)

    def test_historical_check_uses_edition_roster_without_model_or_inferred_rate(self):
        from paperpilot import conference_acceptance as stats
        links = [('https://openreview.net/forum?id='+key,'paper') for key in ('a','b','a')]
        def fetch(url, domains, **kwargs):
            if url == stats.CORL_ROSTER:
                self.assertTrue(sources.allowed(url, domains))
                return url,'Oral papers and Poster papers',links
            raise OSError('offline')
        reg = next(item for item in c.REGISTRY if item['id']=='corl')
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            with patch.dict(stats.BASE,corl=[dict(year=2023,source=stats.CORL_ROSTER)]), patch.object(sources,'fetch_page',side_effect=fetch) as get, patch.object(stats.providers,'generate') as model:
                info = stats.refresh(reg,{},'2026-12-04',2023)
                self.assertEqual(get.call_args_list[0].args[0],stats.CORL_ROSTER)
                self.assertIn('更新 1 届',info)
                self.assertIn('访问失败',info)
                self.assertIn('来源未变',stats.refresh(reg,{},'2026-12-04',2023))
                model.assert_not_called()
            row, = store.get('conference_acceptance','corl')['rows']
            self.assertEqual((row['year'],row['accepted'],row['submitted'],row['rate']),(2023,2,None,None))

    def test_roster_survives_model_failure_and_unprocessed_page_is_retried(self):
        from paperpilot import conference_acceptance as stats
        roster = dict(year=2024,accepted=2,submitted=None,rate=None,source=stats.AAAI_ROSTER)
        text = 'AAAI-24: Main Track\nMain Track 123 one\nMain Track 456 two'
        self.assertEqual(stats.roster_count(stats.AAAI_ROSTER,text,[])[:2],(2024,2))
        self.assertIsNone(stats.roster_count(stats.AAAI_ROSTER,text+'\nMain Track 123 repeated',[]))
        pages = [dict(id='1',url=stats.AAAI_ROSTER,roster=roster),dict(id='2',url='https://aaai.org/stats',text='AAAI 2024')]
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            with patch.dict(stats.BASE,aaai=[]), patch.object(stats,'collect',return_value=(pages,[(p['url'],True) for p in pages])), patch.object(stats.providers,'generate',side_effect=[ValueError('timeout'),{'value':{'rows':[]}}]) as model:
                reg = dict(id='aaai',name='AAAI')
                self.assertIn('模型核查失败',stats.refresh(reg,{},'2026-12-04',2024))
                self.assertEqual(store.get('conference_acceptance','aaai')['rows'],[roster])
                stats.refresh(reg,{},'2026-12-04',2024)
                self.assertEqual(model.call_count,2)

    def test_manual_lookup_can_complete_an_existing_partial_record(self):
        from paperpilot import conference_acceptance as stats
        accepted = dict(year=2023,accepted=20,submitted=None,rate=None,source='https://example.org/accepted')
        page = dict(id='1',url='https://example.org/submitted',text='Test 2023. Main track received 98 submissions.')
        raw = dict(year=2023,submitted=98,accepted=None,rate=None,source='1',yearQuote='Test 2023',quote=page['text'])
        with tempfile.TemporaryDirectory() as temp, store.scope({'directory':Path(temp)}):
            store.init()
            with patch.dict(stats.BASE,test=[accepted]), patch.object(stats,'collect',return_value=([page],[(page['url'],True)])), patch.object(stats.providers,'generate',return_value={'value':{'rows':[raw]}}):
                stats.refresh(dict(id='test',name='Test'),{},'2026-12-04',2023)
                row, = stats.current()['test']
                self.assertEqual((row['accepted'],row['submitted'],row['source'],row['submittedSource']),(20,98,accepted['source'],page['url']))
                with self.assertRaises(ValueError):
                    stats.complement_counts(accepted,dict(year=2023,accepted=None,submitted=10))
