# SPDX-License-Identifier: GPL-3.0-only
import tempfile
import unittest
from pathlib import Path
import wave
import subprocess
from prompts import build


class PromptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.fake = self.root / "fake"
        self.fake.write_text("""#!/usr/bin/env python3
import sys, wave
assert sys.stdin.buffer.read().decode().strip() == 'Проверка'
with wave.open(sys.argv[sys.argv.index('-f') + 1], 'wb') as audio:
    audio.setparams((2, 2, 22050, 0, 'NONE', ''))
    audio.writeframes(bytes(22050 * 4))
""")
        self.fake.chmod(0o700)

    def render(self, data, **kw):
        build(data, "mock.onnx", self.root, str(self.fake), **kw)

    def test_audio(self):
        self.render(dict(test="Проверка"))
        with wave.open(str(self.root / "test.wav")) as audio:
            self.assertEqual(audio.getparams()[:4], (1, 2, 8000, 8000))

    def test_invalid_input(self):
        for data in [{"../bad":"x"}, {"ok":" "}, {}, {"x":"a"*501}]:
            with self.assertRaises(ValueError):
                self.render(data)

    def test_preserve(self):
        target = self.root / "test.wav"
        target.write_bytes(b"old")
        with self.assertRaises(FileExistsError):
            self.render(dict(test="Проверка"))
        self.assertEqual(target.read_bytes(), b"old")
        self.render(dict(test="Проверка"), replace=True)
        self.assertTrue(target.read_bytes().startswith(b"RIFF"))

    def test_failed_batch(self):
        self.fake.write_text("#!/bin/sh\nexit 1\n")
        with self.assertRaises(subprocess.CalledProcessError):
            self.render(dict(test="Проверка"))
        self.assertEqual(list(self.root.iterdir()), [self.fake])
