import unittest
from unittest.mock import patch

import test_core
from paperpilot import store, translation_marks as marks, user_profile


class TranslationMarks(unittest.TestCase):
    setUp = test_core.Core.setUp
    tearDown = test_core.Core.tearDown
    wait_job = test_core.Core.wait_job

    def test_selection_is_verbatim_personalized_and_reusable_without_pdf(self):
        text = '# 实验结果与讨论\n较强的模拟扰动能提高跨环境成功率。\n```\n完全排除这段代码内容。\n```'
        p = {'id': 'a'*20, 'pdf_released': True, 'ai_recommended': True, 'reading_focus': '误差来源',
             'translation': {'generated_at': 'v1', 'sections': [{'translation': text}]}}
        store.save('paper', p)
        user_profile.save({'mainlines': [{'title': '跨环境泛化', 'detail': ''}]})
        def generate(config, system, messages, **kwargs):
            prompt = messages[0]['content']
            self.assertIn('跨环境泛化', prompt)
            self.assertIn('误差来源', prompt)
            self.assertNotIn('代码内容', prompt)
            return {'value': {'selected': [{'id': 1, 'kind':'evidence', 'focus':True}]}, 'usage': {}, 'provider': 'fixture', 'model': 'fixture'}
        with patch('paperpilot.providers.generate', side_effect=generate) as model:
            done = self.wait_job(marks.start(p['id'], 'v1'))
            self.assertEqual(done['status'], 'completed', done)
            saved = marks.start(p['id'], 'v1')['annotations']
            self.assertEqual(saved['sections'], [[{'quote':'较强的模拟扰动能提高跨环境成功率。', 'kind':'evidence', 'focus':True}]])
            self.assertEqual(model.call_count, 1)
        self.assertEqual(store.get('paper', p['id'])['translation']['sections'], p['translation']['sections'])
        user_profile.save({'mainline': '新的研究重点'})
        with patch('paperpilot.providers.generate', return_value={'value': {'selected': [111]}}):
            self.assertEqual(self.wait_job(marks.start(p['id'], 'v1'))['status'], 'failed')
        self.assertEqual(store.get('paper', p['id'])['translation']['annotations'], saved)

    def test_upgrade_saved_translation_and_report_without_regeneration(self):
        motivation = '静止场景也在重复计算相同动作。'
        evidence = {'quote': '静止场景节省了计算。', 'kind': 'evidence', 'focus': False}
        paragraphs = [motivation, evidence['quote']]
        translation = {'version': 2, 'sections': [[evidence]]}
        block = {'paragraphs': paragraphs, 'annotations': [evidence], 'figures': ['F1']}
        paper = {'id': 'd'*20, 'pdf_released': True,
                 'translation': {'generated_at': 't', 'annotations': translation,
                                 'sections': [{'translation': '\n'.join(paragraphs)}]},
                 'report': {'generated_at': 'r', 'sections': [{'key': 'method', 'blocks': [block]}]}}
        store.save('paper', paper)

        def select(config, system, messages, **kwargs):
            fields = kwargs['schema']['properties']['selected']['items']['properties']
            self.assertEqual(fields['kind']['enum'], ['motivation'])
            return {'value': {'selected': [{'id': 1, 'kind': 'motivation', 'focus': False}]},
                    'usage': {}, 'provider': 'fixture', 'model': 'fixture'}

        expected = [evidence, {'quote': motivation, 'kind': 'motivation', 'focus': False}]
        with patch('paperpilot.providers.generate', side_effect=select) as model:
            for target, version in [('report', 'r'), ('translation', 't')]:
                result = self.wait_job(marks.start(paper['id'], version, target))
                self.assertEqual(result['status'], 'completed', result)
                marks.start(paper['id'], version, target)
            self.assertEqual(model.call_count, 2)
        updated = store.get('paper', paper['id'])
        self.assertEqual(updated['report']['sections'][0]['blocks'][0], {**block, 'annotations': expected})
        self.assertEqual(updated['translation']['annotations']['sections'], [expected])
        self.assertEqual(updated['translation']['sections'], paper['translation']['sections'])
        self.assertEqual(updated['report']['annotation_version'], marks.reading_marks.VERSION)

    def test_changed_translation_does_not_receive_pending_marks(self):
        p = {'id': 'b'*20, 'translation': {'generated_at': 'v1', 'sections': [{'translation': '只在高噪声条件下观察到提升。'}]}}
        store.save('paper', p)
        def change(*args, **kwargs):
            p['translation']['sections'][0]['translation'] = '不同版本的译文。'
            store.save('paper', p)
            return {'value': {'selected': [{'id': 1, 'kind':'evidence', 'focus':True}]}, 'provider': 'fixture', 'model': 'fixture', 'usage': {}}
        with patch('paperpilot.providers.generate', side_effect=change):
            job = self.wait_job(marks.start(p['id'], 'v1'))
        self.assertEqual(job['status'], 'failed')
        self.assertNotIn('annotations', store.get('paper', p['id'])['translation'])
