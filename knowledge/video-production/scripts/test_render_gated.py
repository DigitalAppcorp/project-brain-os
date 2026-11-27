#!/usr/bin/env python3
"""Fixture tests for render_gated.py (L-038, L-050). Subprocess calls are mocked: no npx/Chrome/ffprobe.

L-003: every gate has a case that must fail and one that must pass. The key failing case is the L-050
log itself: `check` says "Check failed" (exit 1) and the render must NOT run.
"""
import importlib.util
import io
import os
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("render_gated", HERE / "render_gated.py")
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)

INDEX = ('<!doctype html><html><body>\n<div id="root" data-composition-id="main" data-start="0" '
         'data-duration="32.367" data-width="1080" data-height="1920">\n'
         '<div class="clip" data-start="0" data-duration="5" data-track-index="0"></div></div></body></html>')


class FakeRun:
    """Records every command; answers check / render / ffprobe like the real tools."""

    def __init__(self, check=(0, "\x1b[32m✓ Check passed\x1b[0m"), render_rc=0, frames=971, write=True):
        self.check, self.render_rc, self.frames, self.write = check, render_rc, frames, write
        self.calls, self.envs = [], []

    def __call__(self, cmd, env=None):
        self.calls.append(cmd)
        self.envs.append(env)
        if "check" in cmd:
            return SimpleNamespace(returncode=self.check[0], stdout=self.check[1], stderr="")
        if "render" in cmd:
            if self.write:
                Path(cmd[cmd.index("-o") + 1]).write_bytes(b"webm")
            return SimpleNamespace(returncode=self.render_rc, stdout="Render complete", stderr="")
        if cmd[0] == "ffprobe":
            return SimpleNamespace(returncode=0, stdout=f"{self.frames}\n", stderr="")
        raise AssertionError(f"unexpected command {cmd}")

    def ran(self, word):
        return any(word in c for c in self.calls)


class RenderGated(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.proj = Path(self.tmp.name) / "mg"
        self.proj.mkdir()
        (self.proj / "index.html").write_text(INDEX, encoding="utf-8")
        self.out = Path(self.tmp.name) / "out" / "overlay.webm"
        self.orig = rg.run

    def tearDown(self):
        rg.run = self.orig
        self.tmp.cleanup()

    def gate(self, fake, *extra):
        rg.run = fake
        so, se = io.StringIO(), io.StringIO()
        with redirect_stdout(so), redirect_stderr(se):
            code = rg.main([str(self.proj), "-o", str(self.out), *extra])
        return code, so.getvalue(), se.getvalue()

    def test_pass_runs_check_render_and_counts_frames(self):     # PASS case
        fake = FakeRun()
        code, out, _ = self.gate(fake)
        self.assertEqual(code, 0, out)
        self.assertIn("RENDER_GATED_PASS", out)
        check, render, probe = fake.calls
        self.assertEqual(check[1:], ["--yes", "hyperframes@0.9.100", "check", "--at-transitions", str(self.proj)])
        self.assertEqual(render[3:], ["render", str(self.proj), "--format", "webm", "--workers", "1", "--quiet",
                                      "--fps", "30", "-o", str(self.out)])
        self.assertIn("-count_frames", probe)
        for env in fake.envs[:2]:
            self.assertEqual((env["DO_NOT_TRACK"], env["HYPERFRAMES_NO_TELEMETRY"]), ("1", "1"))

    def test_failed_check_never_renders(self):                    # FAIL case: the L-050 log
        log = ("Lint\n  0 error(s), 1 warning(s)\nRuntime\n  \x1b[31m✗ page_error: frac is not defined\x1b[0m\n"
               "    index.html [data-composition-id] t=0s\n  1 error(s), 0 warning(s)\n◇  Check failed\n")
        fake = FakeRun(check=(1, log))
        code, out, err = self.gate(fake)
        self.assertEqual(code, 1)
        self.assertFalse(fake.ran("render"))
        self.assertIn("render NOT started", err)
        self.assertIn("✗ page_error: frac is not defined", err)    # the reason is shown, not progress spam
        self.assertNotIn("0 error(s), 1 warning", err)

    def test_exit_zero_without_check_passed_never_renders(self):
        fake = FakeRun(check=(0, "page_error: frac is not defined"))   # L-038: exit code alone is not trusted
        code, _, _ = self.gate(fake)
        self.assertEqual(code, 1)
        self.assertFalse(fake.ran("render"))

    def test_render_failure_stops(self):
        fake = FakeRun(render_rc=1, write=False)
        code, _, _ = self.gate(fake)
        self.assertEqual(code, 2)
        self.assertFalse(any(c[0] == "ffprobe" for c in fake.calls))

    def test_missing_output_fails(self):
        code, _, err = self.gate(FakeRun(write=False))
        self.assertEqual(code, 3)
        self.assertIn("does not exist", err)

    def test_stale_output_fails(self):                             # L-038: never measure an old artifact
        self.out.parent.mkdir(parents=True)
        self.out.write_bytes(b"old")
        old = time.time() - 3600
        os.utime(self.out, (old, old))
        code, _, err = self.gate(FakeRun(write=False))
        self.assertEqual(code, 3)
        self.assertIn("stale", err)

    def test_frame_count_tolerance(self):
        self.assertEqual(self.gate(FakeRun(frames=972))[0], 0)    # round(32.367*30)=971, +/-1 allowed
        self.assertEqual(self.gate(FakeRun(frames=965))[0], 3)    # truncated render

    def test_fps_from_composition_and_override(self):
        (self.proj / "index.html").write_text(INDEX.replace('data-start="0" data-duration="32.367"',
                                                            'data-fps="24" data-start="0" data-duration="32.367"', 1),
                                              encoding="utf-8")
        self.assertEqual(rg.composition_timing(self.proj), (32.367, "24"))
        self.assertEqual(self.gate(FakeRun(frames=777))[0], 0)    # 32.367*24 = 776.8
        self.assertEqual(self.gate(FakeRun(frames=971), "--fps", "30")[0], 0)
        self.assertEqual(rg.expected_frames(10, "30000/1001"), 300)

    def test_missing_project_is_setup_error(self):
        (self.proj / "index.html").unlink()
        fake = FakeRun()
        self.assertEqual(self.gate(fake)[0], 4)
        self.assertEqual(fake.calls, [])


if __name__ == "__main__":
    unittest.main()
