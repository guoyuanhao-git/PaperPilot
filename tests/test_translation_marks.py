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
