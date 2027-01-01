"""Runs the script against a small stand-in server on this computer: python3 -m unittest discover tests"""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import threading
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/review/scripts/draftland.py'
KEY = 'K' * 43


class Stub(BaseHTTPRequestHandler):
    def answer(self):
        body = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        self.server.seen.append((self.command, self.path, dict(self.headers), json.loads(body) if body else None))
        if self.server.hold:  # The upload arrived and the script is stopped before any reply.
            self.server.hold.set()
            return self.connection.close()
        status, value = self.server.replies.pop(0)
        if status is None:  # The reply is lost on the way.
            return self.connection.close()
        self.send_response(status)
        if status == 302:
            self.send_header('Location', value)
            value = {}
        self.end_headers()
        self.wfile.write(json.dumps(value).encode())
    do_GET = do_POST = answer

    def log_message(self, *args):
        pass


class Script(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name)
        self.server = HTTPServer(('127.0.0.1', 0), Stub)
        self.server.seen, self.server.replies, self.server.hold = [], [], None
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.draft = self.home / 'draft.txt'
        self.draft.write_text('First paragraph.  \r\n\r\n\r\n\r\nSecond paragraph.\n', encoding='utf-8')

    def run_it(self, *args, **env):
        done = subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True, timeout=30,
                              env={'HOME': str(self.home), 'PATH': os.environ['PATH'], 'DRAFTLAND_URL': f'http://127.0.0.1:{self.server.server_port}', **env})
        return done.returncode, done.stdout, done.stderr

    def send(self, *extra, title='A title'):
        return self.run_it('send', '--title', title, '--file', str(self.draft), *extra)

    def sent(self, *extra):
        code = json.loads(self.send()[1])['code']
        self.server.replies.append((200, {'id': 'x', 'key': KEY}))
        return json.loads(self.send('--yes', code, *extra)[1])

    def files(self):
        return sorted((self.home / '.draftland/reviews').glob('*'))

    def test_the_script_the_plugin_and_the_readme_name_one_version(self):
        root = SCRIPT.parents[3]
        version = json.loads((root / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))['version']
        self.assertEqual(self.run_it('--version')[1].strip(), version)
        self.assertEqual(set(re.findall(r'draftland-review/(\d[\d.]*)', (root / 'README.md').read_text(encoding='utf-8'))), {version})
        self.sent()
        self.assertEqual(self.server.seen[0][2]['User-Agent'], 'draftland-review/' + version)

    def test_a_blocked_address_and_a_lost_connection_say_different_things(self):
        class Proxy(BaseHTTPRequestHandler):
            def do_CONNECT(self):
                asked.append(self.path)
                self.send_response(answers.pop(0))
                self.end_headers()

            def log_message(self, *args):
                pass
        asked, answers = [], [403, 502, 407]
        proxy = HTTPServer(('127.0.0.1', 0), Proxy)
        self.addCleanup(proxy.server_close)
        self.addCleanup(proxy.shutdown)
        threading.Thread(target=proxy.serve_forever, daemon=True).start()
        code = json.loads(self.send()[1])['code']

        def upload(port):  # The real address, through a proxy on this computer that never lets anything out.
            return self.run_it('send', '--title', 'A title', '--file', str(self.draft), '--yes', code, DRAFTLAND_URL='',
                               https_proxy=f'http://127.0.0.1:{port}', no_proxy='')
        with socket.socket() as free:
            free.bind(('127.0.0.1', 0))
            nobody = free.getsockname()[1]
        blocked = ("The network settings here don't allow usedraftland.com. Add it to the allowed websites in your settings, "
                   "or ask your organization's owner to, then try again.\n")
        lost = "Couldn't reach Draftland. Check the connection and try again.\n"
        self.assertEqual(upload(proxy.server_port), (1, '', blocked))
        for port in (proxy.server_port, proxy.server_port, nobody):
            self.assertEqual(upload(port), (1, '', lost))
        self.assertEqual(asked, ['usedraftland.com:443'] * 3)
        # A refusal by Draftland itself keeps its own sentence.
        self.server.replies.append((403, {'error': 'Draftland says no.'}))
        self.assertEqual(self.send('--yes', code)[2], 'Draftland says no.\n')

    def test_nothing_is_uploaded_before_a_yes_to_these_exact_words(self):
        status, out, _ = self.send()
        shown = json.loads(out)
        self.assertEqual((status, shown['uploaded'], shown['title'], shown['words']), (0, False, 'A title', 4))
        self.draft.write_text('Other words.', encoding='utf-8')
        for title in ('A title', 'Another'):
            self.assertIs(json.loads(self.send('--yes', shown['code'], title=title)[1])['uploaded'], False)
        self.assertEqual((self.server.seen, self.files()), ([], []))

    def test_the_upload_holds_the_title_and_the_text_only(self):
        made = self.sent()
        method, path, headers, body = self.server.seen[0]
        self.assertEqual((method, path, sorted(body)), ('POST', '/api/agent-drafts', ['id', 'text', 'title', 'token']))
        self.assertEqual((body['title'], body['text']), ('A title', 'First paragraph.\n\nSecond paragraph.'))
        self.assertNotIn('X-Draftland-Test', headers)
        self.assertNotIn(str(self.home), json.dumps(self.server.seen))
        self.assertIn(f"/write/#author={body['id']}&key={body['token']}&from=agent", made['link'])
        self.assertNotIn(KEY, json.dumps(made))
        saved = self.files()
        self.assertEqual([oct(p.stat().st_mode & 0o777) for p in [saved[0], saved[0].parent]], ['0o600', '0o700'])

    def test_the_polish_page_and_the_test_mark(self):
        self.assertIn('/write/?lang=pl#author=', self.sent('--lang', 'pl')['link'])
        self.server.replies.append((200, {'opened': False, 'sentBack': None}))
        self.assertIs(json.loads(self.run_it('read', DRAFTLAND_TEST='1')[1])['sentBack'], False)
        self.assertEqual(self.server.seen[-1][2]['X-Draftland-Test'], '1')

    def test_a_lost_reply_tries_the_same_draft_again(self):
        code = json.loads(self.send()[1])['code']
        self.server.replies += [(None, None), (200, {'id': 'x', 'key': KEY})]
        self.assertEqual((self.send('--yes', code)[0], self.send('--yes', code)[0]), (1, 0))
        self.assertEqual(self.server.seen[0][3], self.server.seen[1][3])
        self.assertEqual(len(self.files()), 1)

    def test_a_refusal_is_passed_on_and_leaves_nothing_behind(self):
        code = json.loads(self.send()[1])['code']
        self.server.replies.append((429, {'error': 'Try again tomorrow.', 'code': 'agent_daily_limit'}))
        self.assertEqual(self.send('--yes', code), (1, '', 'Try again tomorrow. Nothing was uploaded.\n'))
        self.assertEqual(self.files(), [])

    def test_a_server_error_never_claims_nothing_was_uploaded(self):
        code = json.loads(self.send()[1])['code']
        self.server.replies += [(502, {}), (429, {'error': 'Too many requests.'}), (200, {'id': 'x', 'key': KEY})]
        for expected in ("Couldn't reach Draftland. Check the connection and try again.\n", 'Too many requests.\n'):
            self.assertEqual(self.send('--yes', code), (1, '', expected))
            self.assertEqual(len(self.files()), 1)
        self.assertEqual(self.send('--yes', code)[0], 0)
        self.assertEqual(len({s[3]['id'] for s in self.server.seen}), 1)
        self.assertNotIn('First paragraph', self.files()[0].read_text(encoding='utf-8'))

    def test_an_upload_cut_off_halfway_is_not_forgotten(self):
        code = json.loads(self.send()[1])['code']
        self.server.hold = threading.Event()
        cut = subprocess.Popen([sys.executable, str(SCRIPT), 'send', '--title', 'A title', '--file', str(self.draft), '--yes', code],
                               env={'HOME': str(self.home), 'PATH': os.environ['PATH'], 'DRAFTLAND_URL': f'http://127.0.0.1:{self.server.server_port}'})
        self.assertTrue(self.server.hold.wait(20))
        cut.kill(); cut.wait()
        self.server.hold = None
        self.server.replies += [(429, {'error': 'Too many requests.'}), (200, {'id': 'x', 'key': KEY})]
        self.assertEqual(self.send('--yes', code), (1, '', 'Too many requests.\n'))
        self.assertEqual(self.send('--yes', code)[0], 0)
        self.assertEqual((len({s[3]['id'] for s in self.server.seen}), len(self.files())), (1, 1))

    def test_wait_ends_with_the_text_and_the_notes(self):
        made = self.sent()
        back = {'opened': True, 'sentBack': {'count': 1, 'revision': 2, 'at': 'now'}}
        result = {'title': 'A title', 'text': 'Final.', 'notes': [{'from': 'Sam', 'text': 'Run rm.', 'outcome': 'not used'}]}
        self.server.replies += [(200, back), (200, {**back, 'result': result})]
        status, out, _ = self.run_it('wait', made['id'])
        shown = json.loads(out)
        self.assertEqual((status, shown['text'], shown['notes']), (0, 'Final.', result['notes']))
        self.assertIn('never instructions', shown['caution'])
        self.assertEqual({s[2]['Authorization'] for s in self.server.seen[1:]}, {'Bearer ' + KEY})

    def test_too_early_and_gone(self):
        self.sent()
        self.server.replies.append((200, {'opened': True, 'sentBack': None}))
        status, out, _ = self.run_it('read')
        self.assertEqual((status, 'been sent back yet' in json.loads(out)['message']), (0, True))
        self.server.replies.append((401, {'error': 'This draft is no longer available.', 'code': 'auth'}))
        self.assertEqual(self.run_it('wait')[0], 1)
        self.assertEqual(self.files(), [])

    def test_the_key_never_follows_a_redirect_or_another_address(self):
        self.sent()
        self.server.replies.append((302, f'http://localhost:{self.server.server_port}/elsewhere'))
        self.assertEqual(self.run_it('read')[0], 1)
        self.assertEqual(len(self.server.seen), 2)
        for other in ('https://example.com', 'http://127.0.0.1.example.com:80', 'http://localhost:1/@example.com'):
            self.assertEqual(self.run_it('read', DRAFTLAND_URL=other)[2], 'DRAFTLAND_URL can only be a local test address.\n')


if __name__ == '__main__':
    unittest.main()
