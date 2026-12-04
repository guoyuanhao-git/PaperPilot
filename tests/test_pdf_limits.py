import io
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from paperpilot import discovery, documents, store
from paperpilot.limits import PAPER_PDF_MAX_BYTES
from paperpilot.server import Handler, TOKEN


class PdfLimits(unittest.TestCase):
    def test_download_keeps_pdf_above_old_limit_and_rejects_over_new_limit(self):
        # Synthetic data the same size as the reported paper; no personal PDF.
        data = b'%PDF-' + b' ' * (44_785_885 - 5)
        response = Mock(url='https://arxiv.org/pdf/2612.02428')
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = data
        with patch.object(discovery.urllib.request, 'urlopen', return_value=response):
            downloaded, _, _ = discovery.download('https://arxiv.org/abs/2612.02428')
            self.assertEqual(downloaded, data)
            response.read.assert_called_once_with(PAPER_PDF_MAX_BYTES + 1)
            response.read.return_value = b' ' * (PAPER_PDF_MAX_BYTES + 1)
            with self.assertRaisesRegex(ValueError, '100 MB'):
                discovery.download('https://arxiv.org/abs/2612.02428')

    def test_ingest_accepts_exact_limit_for_separate_accounts(self):
        data = b'%PDF-' + b' ' * (PAPER_PDF_MAX_BYTES - 5)
        extracted = ([{'page': 1, 'text': 'Synthetic paper fixture.'}], [], {}, 'Fixture')
        with tempfile.TemporaryDirectory() as temp, patch.object(documents, 'extract_pdf', return_value=extracted), patch.object(documents, 'inventory'), patch('paperpilot.paper_abstracts.prepare'):
            for account in ('first', 'second'):
                with store.scope({'directory': Path(temp) / account}):
                    store.init()
                    paper = documents.ingest(data, 'fixture.pdf')
                    self.assertEqual((documents.directory(paper['id']) / 'source.pdf').stat().st_size, PAPER_PDF_MAX_BYTES)
                    with self.assertRaisesRegex(ValueError, '100 MB'):
                        documents.ingest(data + b' ', 'too-large.pdf')

    def test_http_larger_limit_applies_only_to_paper_upload(self):
        data = b'%PDF-' + b' ' * (41 * 1024 * 1024)
        handler = SimpleNamespace(path='/api/upload', safe_origin=lambda: None,
                                  headers={'X-PaperPilot-Token': TOKEN, 'Content-Length': str(len(data))},
                                  rfile=io.BytesIO(data), response=Mock())
        with patch.object(documents, 'ingest', return_value={'id': 'fixture'}) as ingest:
            Handler.post(handler)
            self.assertEqual(len(ingest.call_args.args[0]), len(data))
            handler.response.assert_called_with({'id': 'fixture'})
        for path, length, message in [('/api/upload', PAPER_PDF_MAX_BYTES + 1, '100 MB'),
                                      ('/api/settings', len(data), '请求大小超出限制')]:
            handler.path = path
            handler.headers['Content-Length'] = str(length)
            handler.rfile = Mock()
            handler.response.reset_mock()
            Handler.post(handler)
            handler.rfile.read.assert_not_called()
            self.assertIn(message, handler.response.call_args.args[0]['error'])
            self.assertEqual(handler.response.call_args.args[1], 400)
