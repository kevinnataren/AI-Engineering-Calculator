"""Real controller, queues, Tcl variables and pseudoterminal. Fake display and sensors."""
import importlib.util
import os
from pathlib import Path
import sys
import tkinter
import unittest
from unittest import mock
import serial


class Navigation(unittest.TestCase):
    def setUp(self):
        ui = mock.MagicMock()
        interp = tkinter.Tcl()
        ui.StringVar.side_effect = lambda **kw: tkinter.StringVar(interp, **kw)
        spec = importlib.util.spec_from_file_location('ui', Path(__file__).resolve().parents[1]/'main.py')
        self.app = app = importlib.util.module_from_spec(spec)
        with mock.patch.dict(sys.modules, tkinter=ui):
            spec.loader.exec_module(app)
        self.ui = ui
        app.show_home()

    def press(self, *keys):
        for k in keys:
            self.app.esp32_key_queue.put('KEY:'+k)
        self.app.poll_esp32_keys()

    @unittest.skipUnless(hasattr(os, 'openpty'), 'Requires Unix pseudo-terminal')
    def test_uart_to_calc(self):
        tx, rx = os.openpty()
        self.addCleanup(os.close, tx)
        self.addCleanup(os.close, rx)
        with serial.Serial(os.ttyname(rx), 115200, timeout=1) as serial_port:
            os.write(tx, b'boot\nKEY:\xff\nKEY:7\r\nKEY:ADD\nKEY:8\nKEY:ENTER\n')
            events = [self.app.read_key(serial_port) for _ in range(6)]
        self.assertEqual(events, [None,None,'KEY:7','KEY:ADD','KEY:8','KEY:ENTER'])
        for event in events[2:]:
            self.app.esp32_key_queue.put(event)
        self.app.poll_esp32_keys()
        self.assertEqual(self.app.expression.get(),'15')

    def test_navigation(self):
        a = self.app
        self.press('CALC','1','BACK','SHIFT','SQUARE','9','RPAREN','ENTER')
        self.assertEqual(a.expression.get(),'3')
        self.press('ANGLE','ENG')
        self.assertEqual(a.angle_mode.get(),'RAD')
        for i in range(1,8):
            self.press(str(i),'DOWN')
            self.assertEqual(a.current_screen,'formula')
            a.active_scroll_widget.yview_scroll.assert_called_with(3,'units')
            self.press('BACK')
            self.assertEqual(a.current_screen,'engineering')
        self.press('BACK')
        self.assertEqual(a.current_screen,'home')
        self.press('STATS','BACK','HOME')
        self.assertEqual(a.expression.get(),'3')

    def test_camera_return_and_clear(self):
        a = self.app
        with mock.patch.object(a,'capture',return_value=b'photo'), \
             mock.patch.object(a,'request',return_value='5 V') as send, \
             mock.patch.object(a.threading,'Thread') as thread:
            thread.side_effect = lambda target,daemon: mock.Mock(start=target)
            self.press('CAMERA','RIGHT','PHOTO')
            a.tick()
            self.press('ENTER','CALC')
            a.tick()
            send.assert_called_once_with(method='ECE 361',photos=(b'photo',))
            self.assertEqual(a.current_screen,'calc')
            self.press('CAMERA')
            self.ui.Text.return_value.insert.assert_called_with('1.0','5 V')
            self.press('LEFT','ENTER','CLEAR')
            a.tick()
            self.assertEqual((a.camera.photos, a.camera.answer),([],''))

    def test_typed_ai(self):
        a = self.app
        self.press('AI','ALPHA','7')
        self.ui.Text.return_value.insert.assert_called_with('insert','7')
        self.ui.Text.return_value.get.return_value = '7 + 8'
        with mock.patch.object(a,'request',return_value='15') as send, \
             mock.patch.object(a.threading,'Thread') as thread:
            thread.side_effect = lambda target,daemon: mock.Mock(start=target)
            self.press('ENTER','CALC')
            a.tick()
            send.assert_called_once_with(question='7 + 8')
            self.press('AI')
            self.assertEqual(a.ai.answer,'15')
            self.press('CLEAR')
            self.assertEqual(a.ai.answer,'')
