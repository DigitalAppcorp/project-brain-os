#!/usr/bin/env python3
"""Contracts for reusable Video Production OS, independent of installed video software."""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULES = [
    'README.md', 'SKILL.md', 'PRODUCTION_PLAYBOOK.md',
    'QUALITY_AND_RIGHTS.md', 'CREATIVE_EVIDENCE_GATE.md', 'EXPERIMENTS_AND_MEASUREMENT.md',
    'TOOLS_AND_EVIDENCE.md', 'templates/CREATIVE_BRIEF.md',
    'templates/SHOTLIST.md', 'templates/EXPERIMENT_SCORECARD.md',
    'scripts/render_smoke.py', 'scripts/test_creative_diversity.py',
    'EDITORIAL_INTELLIGENCE.md', 'REFERENCE_CASEBOOK.md',
    'INTENT_AND_STORY_STRATEGY.md', 'ELITE_STUDIO_WORKFLOW.md',
    'STRATEGY_REGRESSION_FIXTURES.md', 'DIRECTORIAL_SCRIPT_TO_SCREEN.md',
    'templates/EDITORIAL_WORKED_EXAMPLE.md', 'scripts/test_editorial_preflight.py',
    'FOOTAGE_EDITING_CRAFT.md', 'templates/EDIT_LOG.md', 'scripts/footage_review.py',
    'MOTION_GRAPHICS_CRAFT.md', 'LEARNING_LOOP.md', 'LESSONS_LEDGER.md', 'scripts/motion_trace.py',
    'scripts/voice_tools.py', 'scripts/test_voice_tools.py', 'templates/hf_seam_helpers.js', 'scripts/filmstrip.py', 'scripts/text_subject_check.py', 'scripts/hf_transform_lint.py', 'SHOOT_TO_APPROVAL.md', 'scripts/ingest_shoot.py', 'scripts/test_ingest_shoot.py',
    'scripts/render_gated.py', 'scripts/test_render_gated.py',
]


class TestVideoOS(unittest.TestCase):
    def test_complete_module(self):
        for name in MODULES:
            with self.subTest(name=name):
                self.assertTrue((ROOT / name).is_file())

    def test_skill_contract(self):
        s = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        self.assertIn('version: 0.9.0', s)
        for token in ('READ_ONLY_AUDIT', 'PILOT_PRODUCTION', 'NOT_VALIDATED',
                      'Marketing Brain', 'Design Intelligence OS', 'derechos',
                      'producción', 'publicar', 'presupuesto'):
            with self.subTest(token=token):
                self.assertIn(token, s)

    def test_four_routes_and_separation_of_validations(self):
        content = (ROOT / 'PRODUCTION_PLAYBOOK.md').read_text(encoding='utf-8')
        for token in ('A. Comercial', 'B. Caricatura', 'C. Contenido natural',
                      'D. Demostración', 'NOT_VALIDATED', 'TECHNICAL_SMOKE_PASS',
                      'PILOT_QA_PASS', 'G7.'):
            with self.subTest(token=token):
                self.assertIn(token, content)

    def test_editorial_contract(self):
        e = (ROOT / 'EDITORIAL_INTELLIGENCE.md').read_text(encoding='utf-8')
        case = (ROOT / 'REFERENCE_CASEBOOK.md').read_text(encoding='utf-8')
        for token in ('Murch', 'J-cut', 'L-cut', 'payoff', 'Actuación', 'Sound', 'video'):
            self.assertIn(token.lower(), e.lower())
        for token in ('R1', 'R2', 'R3', 'PAZO', 'No copiar'):
            self.assertIn(token.lower(), case.lower())

    def test_creative_evidence_gate(self):
        c = (ROOT / 'CREATIVE_EVIDENCE_GATE.md').read_text(encoding='utf-8')
        for token in ('DIVERSITY_NOT_DEMONSTRATED', 'CREATIVE_FAIL', 'real product', 'ffmpeg', 'sound on', 'audience'):
            with self.subTest(token=token):
                self.assertIn(token, c)

    def test_directorial_package_gates(self):
        d = (ROOT / 'DIRECTORIAL_SCRIPT_TO_SCREEN.md').read_text(encoding='utf-8')
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        for token in ('D0 STORY', 'D1 ASSET/ART', 'D2 MOTION/ACTING', 'D3 ANIMATIC',
                      'D4 FINAL COMPOSITING', 'D5 QA', 'Guion técnico',
                      'escenario', 'licencias', 'NOT_TESTED'):
            with self.subTest(token=token):
                self.assertIn(token, d)
        self.assertIn('DIRECTORIAL_SCRIPT_TO_SCREEN.md', skill)

    def test_footage_editing_craft(self):
        f = (ROOT / 'FOOTAGE_EDITING_CRAFT.md').read_text(encoding='utf-8')
        for token in ('NEEDS_HUMAN_VIEWING', 'COVERAGE_GAP', 'VFR', 'HDR', '14 LUFS',  # ASCII-safe tokens (L-005)
                      'paper edit', 'room tone', 'Zonas seguras', 'footage_review.py'):
            with self.subTest(token=token):
                self.assertIn(token, f)
        self.assertIn('FOOTAGE_EDITING_CRAFT.md', (ROOT / 'SKILL.md').read_text(encoding='utf-8'))
        ast.parse((ROOT / 'scripts/footage_review.py').read_text(encoding='utf-8'))

    def test_motion_graphics_specialty(self):
        m = (ROOT / 'MOTION_GRAPHICS_CRAFT.md').read_text(encoding='utf-8')
        for token in ('Ley del vector', 'idle wobble', 'cut-the-curve', 'motion_trace.py',
                      'NEEDS_HUMAN_VIEWING', 'NO SIRVE', 'DOC_VERIFIED', 'NOT_TESTED', 'LEARNING_LOOP.md'):
            with self.subTest(token=token):
                self.assertIn(token, m)
        ast.parse((ROOT / 'scripts/motion_trace.py').read_text(encoding='utf-8'))

    def test_learning_loop_is_unbreakable_and_first(self):
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        loop = (ROOT / 'LEARNING_LOOP.md').read_text(encoding='utf-8')
        self.assertIn('REGLA L0 IRROMPIBLE', skill)
        self.assertLess(skill.index('REGLA L0 IRROMPIBLE'), skill.index('## v0.7'))
        for token in ('IRROMPIBLE', 'HYPOTHESIS', 'RETIRED', 'ERROR', 'ACIERTO', 'check', 'no significa reentrenar'):
            with self.subTest(token=token):
                self.assertIn(token.lower(), loop.lower())

    def test_ledger_entries_are_evidenced(self):
        ledger = (ROOT / 'LESSONS_LEDGER.md').read_text(encoding='utf-8')
        entries = re.split(r'^### ', ledger, flags=re.M)[1:]
        self.assertGreater(len(entries), 0)
        ids = [e.split(' ')[0] for e in entries]
        self.assertEqual(len(ids), len(set(ids)), 'duplicate lesson ids')
        for e in entries:
            head = e.splitlines()[0]
            with self.subTest(entry=head):
                self.assertRegex(head, r'^L-\d{3} · \d{4}-\d{2}-\d{2} · (ERROR|ACIERTO) · (UNIVERSAL|USER|PROJECT) · (ACTIVE|HYPOTHESIS|RETIRED)$')
                self.assertIn('- Evidencia:', e)
                self.assertIn('- Regla:', e)
                if 'ACTIVE' in head:
                    self.assertIn(head.split(' ')[0], ledger.split('\n---\n')[0], 'active rule missing from summary table')

    def test_v08_tools_wired(self):
        skill = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
        mg = (ROOT / 'MOTION_GRAPHICS_CRAFT.md').read_text(encoding='utf-8')
        fe = (ROOT / 'FOOTAGE_EDITING_CRAFT.md').read_text(encoding='utf-8')
        seams = (ROOT / 'templates/hf_seam_helpers.js').read_text(encoding='utf-8')
        for token in ('voice_tools.py', 'hf_seam_helpers.js', 'L-027', 'L-030'):
            with self.subTest(token=token):
                self.assertIn(token, skill)
        self.assertIn('hf_seam_helpers.js', mg)
        self.assertIn('voice_tools.py', fe)
        for token in ('function makeSeams', 'ctcIn', 'ctcOutHard', 'F1 / 2'):
            self.assertIn(token, seams)
        ast.parse((ROOT / 'scripts/voice_tools.py').read_text(encoding='utf-8'))

    def test_clause9_escalations_wired(self):       # L-043/L-046/L-048 -> bracket; L-038/L-050 -> render_gated
        fe = (ROOT / 'FOOTAGE_EDITING_CRAFT.md').read_text(encoding='utf-8')
        mg = (ROOT / 'MOTION_GRAPHICS_CRAFT.md').read_text(encoding='utf-8')
        tools = (ROOT / 'TOOLS_AND_EVIDENCE.md').read_text(encoding='utf-8')
        cons = (ROOT / 'LESSONS_LEDGER.md').read_text(encoding='utf-8').split('## Consolidación 2026-11-27')[1]
        self.assertIn('voice_tools.py bracket', fe)
        self.assertIn('render_gated.py', mg)
        for token in ('bracket', 'render_gated.py'):
            self.assertIn(token, tools)
        self.assertNotIn('PENDIENTE', cons.split('## ')[0])
        vt = (ROOT / 'scripts/voice_tools.py').read_text(encoding='utf-8')
        self.assertIn('def bracket(', vt)
        self.assertIn('"bracket"', vt)
        ast.parse((ROOT / 'scripts/render_gated.py').read_text(encoding='utf-8'))

    def test_privacy_and_experiment_guards(self):
        q = (ROOT / 'QUALITY_AND_RIGHTS.md').read_text(encoding='utf-8')
        e = (ROOT / 'EXPERIMENTS_AND_MEASUREMENT.md').read_text(encoding='utf-8')
        for token in ('licencia', 'testimonios', 'ffprobe', 'subtítulos', 'FTC'):
            self.assertIn(token, q)
        for token in ('denominador', 'INSUFFICIENT_DATA', 'Ronda 0', 'Ronda 1', 'Ronda 2'):
            self.assertIn(token, e)

    def test_relative_markdown_links_and_runnable_python(self):
        for name in MODULES:
            if not name.endswith('.md'):
                continue
            text = (ROOT / name).read_text(encoding='utf-8')
            for target in re.findall(r'\]\(([^)]+)\)', text):
                if target.startswith(('https://','http://','#','mailto:')):
                    continue
                if '#' in target:
                    target = target.split('#')[0]
                self.assertTrue((ROOT / name).parent.joinpath(target).exists(),
                                f'{name} refers to missing {target}')
        ast.parse((ROOT / 'scripts/render_smoke.py').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
