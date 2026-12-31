import base64
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase, mock
import handheld as h


class Calculator(TestCase):
    def test_numeric(self):
        for e, expected in [('7+8×9', '79'), ('sqrt(81)', '9'), ('2^3', '8'),
                            ('1÷8','0.125'), ('ln(e)', '1'), ('log(100)','2'),
                            ('sin(30)', '0.5'), ('cos(90)', '0'), ('x+x','2*x')]:
            with self.subTest(e=e):
                self.assertEqual(h.evaluate(e), expected)
        self.assertEqual(h.evaluate('sin(pi/2)', 'RAD'), '1')
        self.assertAlmostEqual(float(h.evaluate('1/(2*pi*1000*10*10^(-6))')),15.915494309,7)

    def test_reject(self):
        for e in ['1/0', 'tan(90)', 'sqrt(-1)', '1e999', '9^9^9', 'pi.__class__',
                  'open("example")', 'x[0]', 'lambda:1', '9'*257, '2//1']:
            with self.subTest(e=e), self.assertRaises((ValueError, ArithmeticError, TypeError)):
                h.evaluate(e)


class Camera(TestCase):
    def test_capture_ram(self):
        with mock.patch('handheld.subprocess.run') as run:
            run.return_value.stdout = b'\xff\xd8jpeg\xff\xd9'
            self.assertEqual(h.capture(), run.return_value.stdout)
            self.assertEqual(run.call_args.args[0][-2:], ['-o','-'])
            run.return_value.stdout = b''
            self.assertRaises(h.SetupError, h.capture)

    def test_session(self):
        s = h.Session()
        for img in range(3):
            token = s.start('capture')
            self.assertIsNone(s.start('capture'))
            s.finish(token, img)
        self.assertIsNone(s.start('capture'))
        self.assertEqual(s.photos, [0,1,2])
        token = s.start('solve')
        s.select('ECE 361')
        self.assertEqual(s.method, 'GENERAL')
        with mock.patch('handheld.time.monotonic', return_value=100):
            s.finish(token, '5 V')
        self.assertEqual(s.deadline, 1000)
        self.assertFalse(s.expire(999.99))
        self.assertEqual(s.answer,'5 V')
        self.assertTrue(s.expire(1000))
        self.assertEqual((s.answer,s.photos), ('',[]))

    def test_clear_during_solve(self):
        s = h.Session(photos=[b'first'])
        t = s.start('solve')
        s.clear()
        t2 = s.start('capture')
        s.finish(t, 'stale')
        self.assertEqual(s.busy, 'capture')
        s.finish(t2, b'second')
        self.assertEqual((s.photos, s.answer), ([b'second'],''))

    def test_no_stale_method_or_error(self):
        s = h.Session(photos=[b'1'], answer='old')
        s.select('ECE 361')
        self.assertFalse(s.answer)
        s.finish(s.start('solve'), None, 'offline')
        self.assertEqual(s.message,'offline')
        self.assertFalse(s.answer)
        s.finish(s.start('solve'), 'answer')
        s.finish(s.start('capture'), b'2')
        self.assertFalse(s.answer)
        self.assertEqual(len(s.photos),2)


class Requests(TestCase):
    @mock.patch('handheld.setting', side_effect=lambda name, default='': default)
    def test_real_sdk_mock_transport(self, setting):
        from openai import OpenAI
        try:
            import httpx2 as http
        except ImportError:
            import httpx as http
        sent = []

        def local(request):
            self.assertEqual(request.url.path, '/v1/responses')
            sent.append(json.loads(request.content))
            return http.Response(200, json={
                'id':'resp_fake','object':'response','status':'completed',
                'model':'gpt-6-astra','created_at':123456789,
                'output':[{'type':'message','id':'msg_fake','role':'assistant',
                           'status':'completed','content':[{'type':'output_text',
                           'text':'Answer: 5 V','annotations':[]}]}]})

        with OpenAI(api_key='offline-test', base_url='https://example.invalid/v1',
                    http_client=http.Client(transport=http.MockTransport(local))) as sdk:
            self.assertEqual(h.request(question='What is 2+3?',client=sdk),'Answer: 5 V')
            for count in (1,2,3):
                images = [bytes([i]) for i in range(count)]
                h.request(photos=images,client=sdk)
                items = sent[-1]['input'][0]['content']
                self.assertEqual(len(items),count+1)
                self.assertEqual([base64.b64decode(im['image_url'].split(',')[1])
                                  for im in items[1:]],images)
                self.assertNotIn('ECE 361',sent[-1]['instructions'])
            h.request(photos=[b'a'],method='ECE 361',client=sdk)
        self.assertIn('COAXIAL',sent[-1]['instructions'])
        self.assertNotIn('Substitute:',sent[-1]['instructions'])
        self.assertIn('Substitute:',sent[0]['instructions'])
        self.assertTrue(all(req['store'] is False for req in sent))
        self.assertTrue(all(req["model"] == "gpt-6-astra" for req in sent))

    def test_guardrails(self):
        fake = mock.Mock()
        with mock.patch('handheld.setting',return_value=''):
            self.assertRaises(h.SetupError,h.request,question='test')
        self.assertRaises(h.SetupError,h.request,photos=[b'a'],method='ECE 361',
                          client=fake,course=Path('no-such-method.txt'))
        self.assertRaises(ValueError,h.request,photos=[b'a']*4,client=fake)
        self.assertRaises(ValueError,h.request,client=fake)
        fake.responses.create.assert_not_called()
        fake.responses.create.return_value = SimpleNamespace(output_text='half',status='incomplete')
        self.assertRaises(h.SetupError,h.request,question='test',client=fake)


class Desktop(TestCase):
    def test_labwc_login(self):
        from tempfile import TemporaryDirectory
        from desktop_start import enable
        with TemporaryDirectory() as folder:
            home = Path(folder)
            dest = home / '.config/labwc/autostart'
            dest.parent.mkdir(parents=True)
            previous = f'other &\n{home}/AI_Calculator/start_calculator.sh &\n'
            dest.write_text(previous)
            enable(home, home / 'new path')
            enable(home, home / 'new path')
            self.assertEqual(dest.read_text(),f"other &\n'{home}/new path/start_calculator.sh' &\n")
            self.assertEqual(next(dest.parent.glob('autostart.backup.*')).read_text(),previous)
            dest.write_text('custom start_calculator.sh &\n')
            self.assertRaises(ValueError, enable, home, home/'more')
            self.assertEqual(dest.read_text(),'custom start_calculator.sh &\n')
