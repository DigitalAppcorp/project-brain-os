#!/usr/bin/env python3
"""Fixture tests for voice_tools.py (L-003: every check has a failing and a passing case).

ffmpeg-only (levels, jumpcut). The whisper-based commands (locate, roundtrip) were validated
on 2026-11-26 against Cantuccio footage: 'camarones' LOCATED [16.4, 17.4], 'zanahoria'
NOT_FOUND; roundtrip correct text PASS 1.0 vs invented text CHECK 0.22.
"""
import importlib.util
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("voice_tools", HERE / "voice_tools.py")
vt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vt)


def make(path, lavfi):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *lavfi, "-ac", "1", str(path)], check=True)


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg required")
class VoiceTools(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        cls.onoff, cls.steady, cls.speech = d / "onoff.wav", d / "steady.wav", d / "speech.wav"
        make(cls.onoff, ["-f", "lavfi", "-i", "sine=f=300:d=8,volume='if(lt(mod(t,2),1),1,0.003)':eval=frame"])
        make(cls.steady, ["-f", "lavfi", "-i", "sine=f=300:d=6"])
        make(cls.speech, ["-f", "lavfi", "-i", "anoisesrc=d=6:c=pink:a=0.05", "-f", "lavfi", "-i",
                          "sine=f=220:d=6,volume='if(lt(mod(t,1.5),0.9),1.2,0)':eval=frame",
                          "-filter_complex", "[0][1]amix=inputs=2:normalize=0"])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_levels_sees_real_dynamics(self):          # L-021: the old meter reported ~3 dB here
        v = [x for _, x in vt.levels(self.onoff)]
        self.assertGreater(vt.pct(v, .9) - vt.pct(v, .1), 40)

    def test_levels_flat_signal_stays_flat(self):
        v = [x for _, x in vt.levels(self.steady)]
        self.assertLess(vt.pct(v, .9) - vt.pct(v, .1), 2)

    def test_jumpcut_finds_bursts_over_noise(self):     # L-022: threshold relative to the range
        lv = vt.levels(self.speech)
        seg = [x for _, x in lv]
        q = vt.pct(seg, .1) + 0.35 * (vt.pct(seg, .9) - vt.pct(seg, .1))
        pieces = vt.jumpcut(lv, 0, 6, q)
        self.assertEqual(len(pieces), 4)
        for (a, b), start in zip(pieces, (0.0, 1.5, 3.0, 4.5)):
            self.assertLess(abs(a - max(0, start - 0.06)), 0.1)
            self.assertLess(abs(b - (start + 0.96)), 0.1)

    def test_jumpcut_never_cuts_continuous_sound(self):
        lv = vt.levels(self.steady)
        self.assertEqual(vt.jumpcut(lv, 0, 6, -40.0), [(0.0, 6.0)])

    def test_fuzzy_presence_tolerates_proper_nouns_only(self):
        heard = vt.norm("hola que esta el chewado en la cocina cantucho tratoria").split()
        exp = vt.norm("Chef Gaudo Cantuccio Trattoria").split()
        self.assertTrue(all(vt.heard(w, i, exp, heard) for i, w in enumerate(exp)))
        self.assertFalse(vt.heard("promociones", 0, ["promociones"], heard))


if __name__ == "__main__":
    unittest.main()
