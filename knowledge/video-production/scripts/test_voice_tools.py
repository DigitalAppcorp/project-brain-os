#!/usr/bin/env python3
"""Fixture tests for voice_tools.py (L-003: every check has a failing and a passing case).

ffmpeg-only (levels, jumpcut). The whisper-based commands (locate, roundtrip) were validated
on 2026-11-26 against Cantuccio footage: 'camarones' LOCATED [16.4, 17.4], 'zanahoria'
NOT_FOUND; roundtrip correct text PASS 1.0 vs invented text CHECK 0.22.
bracket logic is tested here with a mocked transcriber and meter (class Bracket, no model needed).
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


def fake_asr(span, full="yo no lo escribo me imagino", cut_end="yo no lo lo lo", cut_start="lo lo me imagino"):
    """Mock whisper: the word comes out only if the window holds all of it. A window that cuts the end of
    the word returns `cut_end` (the real case: 93.0-99.80 -> 'yo no lo lo lo', L-043); one that cuts its
    start returns `cut_start`."""
    ws, we = span

    def tr(path, start, dur, lang="es"):
        if start > ws + 1e-6:
            return cut_start
        return full if start + dur >= we - 1e-6 else cut_end
    return tr


def fake_levels(valleys, floor=-12.0):
    """Mock meter: 10 ms windows at `floor` dB with the given (t, dB) valleys."""
    def lv(path, win=0.02, start=None, end=None):
        out, t = [], start
        while t <= end + 1e-9:
            out.append((round(t, 3), next((d for x, d in valleys if abs(x - t) < 1e-6), floor)))
            t = round(t + 0.01, 3)
        return out
    return lv


ESCRIBO = (99.45, 99.86)   # mock word span: complete from the 99.90 window, as measured in L-043


class Bracket(unittest.TestCase):
    """Fixtures for `voice_tools.py bracket` (L-043, L-046, L-048). Mocked transcriber: no model needed.
    Real run 2026-11-27 on 20261122_163215.mp4 is recorded in TOOLS_AND_EVIDENCE.md."""

    def test_end_reproduces_escribo_case(self):          # PASS case with the L-043 numbers
        rep = vt.bracket("clip", ["escribo"], 99.70, 100.20, "end", anchor=93.0, transcriber=fake_asr(ESCRIBO),
                         leveler=fake_levels([(99.97, -31.0), (100.08, -25.0)]))
        self.assertEqual(rep["verdict"], "COMPLETE")
        self.assertAlmostEqual(rep["complete_at"], 99.90)
        self.assertAlmostEqual(rep["cut_at"], 99.97)
        self.assertEqual(rep["valley_dB"], -31.0)
        self.assertEqual(rep["windows"][1], {"window": [93.0, 99.8], "heard": False, "text": "yo no lo lo lo"})
        self.assertTrue(all(w["window"][1] - w["window"][0] >= 6 for w in rep["windows"]))

    def test_whisper_word_time_cut_fails(self):          # FAIL case: the 99.74 cut of v01 loses "escribo"
        self.assertFalse(vt.has_word(fake_asr(ESCRIBO)("clip", 93.0, 99.74 - 93.0), ["escribo"]))

    def test_end_never_cuts_before_completion(self):     # a deeper valley BEFORE completion is ignored
        rep = vt.bracket("clip", ["escribo"], 99.70, 100.20, "end", anchor=93.0, transcriber=fake_asr(ESCRIBO),
                         leveler=fake_levels([(99.80, -60.0), (99.95, -30.0)]))
        self.assertAlmostEqual(rep["cut_at"], 99.95)
        self.assertGreaterEqual(rep["cut_at"], rep["complete_at"])

    def test_clipped_word_does_not_count(self):          # exact alias by default; fuzzy only on request
        self.assertFalse(vt.has_word("yo no lo escrib", ["escribo"]))
        self.assertTrue(vt.has_word("yo no lo escrib", ["escribo"], thr=0.8))
        self.assertTrue(vt.has_word("en la cocina can tuccio", ["cantuccio"]))   # joined tokens, like heard()

    def test_word_absent_is_not_found(self):
        rep = vt.bracket("clip", ["zanahoria"], 99.70, 100.00, "end", anchor=93.0, transcriber=fake_asr(ESCRIBO),
                         leveler=fake_levels([]))
        self.assertEqual(rep["verdict"], "NOT_FOUND")
        self.assertIsNone(rep["cut_at"])

    def test_one_flaky_window_is_not_enough(self):       # L-025: a hit must be confirmed by the next window
        base = fake_asr(ESCRIBO)
        tr = lambda p, s, d, lang="es": "yo no lo escribo" if abs(s + d - 99.70) < 1e-6 else base(p, s, d, lang)
        rep = vt.bracket("clip", ["escribo"], 99.70, 100.20, "end", anchor=93.0, transcriber=tr,
                         leveler=fake_levels([(99.97, -31.0)]))
        self.assertAlmostEqual(rep["complete_at"], 99.90)

    def test_heard_from_first_window_is_only_a_bound(self):
        rep = vt.bracket("clip", ["escribo"], 99.90, 100.20, "end", anchor=93.0, transcriber=fake_asr(ESCRIBO),
                         leveler=fake_levels([(99.97, -31.0)]))
        self.assertEqual(rep["verdict"], "BOUND_ONLY")

    def test_start_side_finds_onset_and_snaps_earlier(self):
        # "me" really starts at 101.02 (L-043); windows begin at candidates and run past the word
        tr = fake_asr((101.02, 101.20), full="me imagino las cosas", cut_end="", cut_start="imagino las cosas")
        rep = vt.bracket("clip", ["me"], 100.50, 101.30, "start", transcriber=tr,
                         leveler=fake_levels([(100.93, -28.0), (101.05, -40.0)]))
        self.assertEqual(rep["verdict"], "COMPLETE")
        self.assertAlmostEqual(rep["complete_at"], 101.0)
        self.assertAlmostEqual(rep["cut_at"], 100.93)     # never later than complete_at: 101.05 is ignored
        self.assertTrue(all(w["window"][1] - w["window"][0] >= 6 for w in rep["windows"]))

    def test_start_side_asr_fill_in_is_corrected_by_levels(self):
        # Real case 2026-11-27 (163215): pause until 101.01, "me" from 101.02, but whisper still heard "Me" in
        # windows starting at 101.1 and 101.2. ASR alone would cut at 101.2 and clip the onset (FAIL case);
        # the quiet-gap snap brings it back to 101.01 (PASS case).
        tr = fake_asr((101.20, 101.40), full="me imagino las cosas", cut_end="", cut_start="y te empiezo a trabajar")
        lv = lambda p, win=0.02, start=None, end=None: [
            (round(start + k * 0.01, 3), -22.0 if start + k * 0.01 < 101.015 else -8.0)
            for k in range(int(round((end - start) / 0.01)) + 1)]
        rep = vt.bracket("clip", ["me"], 100.60, 101.30, "start", transcriber=tr, leveler=lv)
        self.assertAlmostEqual(rep["complete_at"], 101.2)          # what whisper alone says: too late
        self.assertAlmostEqual(rep["cut_at"], 101.01)
        self.assertLess(rep["valley_dB"], rep["quiet_dB"])

    def test_start_side_without_quiet_gap_refuses_to_cut(self):
        tr = fake_asr((101.02, 101.20), full="me imagino", cut_end="", cut_start="imagino")
        rep = vt.bracket("clip", ["me"], 100.50, 101.30, "start", transcriber=tr, leveler=fake_levels([]))
        self.assertEqual(rep["verdict"], "NO_QUIET_GAP")
        self.assertIsNone(rep["cut_at"])

    def test_start_side_word_missing_from_first_window(self):
        tr = fake_asr((101.02, 101.20), full="me imagino", cut_end="", cut_start="imagino")
        rep = vt.bracket("clip", ["me"], 101.10, 101.40, "start", transcriber=tr, leveler=fake_levels([]))
        self.assertEqual(rep["verdict"], "NOT_FOUND")

    def test_short_windows_are_refused(self):            # L-023
        with self.assertRaises(ValueError):
            vt.bracket("clip", ["escribo"], 99.7, 100.2, "end", win=3.0, transcriber=fake_asr(ESCRIBO))
        with self.assertRaises(ValueError):
            vt.bracket("clip", ["escribo"], 2.0, 3.0, "end", transcriber=fake_asr(ESCRIBO))   # clip start < 6 s


if __name__ == "__main__":
    unittest.main()
