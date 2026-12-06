"""Fixtures for ingest_shoot flags (L-003: a case that must fire and one that must not, for each flag)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ingest_shoot as m  # noqa: E402


class Flags(unittest.TestCase):
    def test_sound_test_strong(self):
        self.assertIn("PRUEBA_DE_SONIDO", m.flags([(0, 3.9, "Uno, dos, uno, sí, sí, uno, dos.")], 3.9))

    def test_sound_test_weak_at_start_of_short_clip(self):
        self.assertIn("PRUEBA_DE_SONIDO", m.flags([(0, 2, "Probando, probando.")], 5.0))

    def test_tasting_is_not_a_sound_test(self):
        # real false positive on Cantuccio 20261122_163215: "probando" = tasting the food
        self.assertNotIn("PRUEBA_DE_SONIDO", m.flags([(81, 86, "son poquitos para que vayan probando, probando.")], 122.8))

    def test_no_speech(self):
        self.assertIn("SIN_VOZ", m.flags([(0, 5, "[Música]")], 8))
        self.assertNotIn("SIN_VOZ", m.flags([(0, 5, "Mi nombre es Gaudo.")], 8))

    def test_hallucination_loop(self):
        self.assertIn("ALUCINACION", m.flags([(59, 60, "no, " * 20)], 100))
        self.assertNotIn("ALUCINACION", m.flags([(0, 5, "Tenemos ravioli de langosta, de espinaca y un tortelloni de pumpkin.")], 10))

    def test_conversation(self):
        segs = [(0, 1, "¿De los raviolis qué tiene?"), (1, 3, "Tenemos ravioli en el menú."), (3, 5, "Ravioli de langosta."), (5, 7, "Muchas gracias.")]
        self.assertIn("CHARLA", m.flags(segs, 10))
        self.assertNotIn("CHARLA", m.flags([(0, 2, "Así es como termina el lobster ravioli.")], 6))


if __name__ == "__main__":
    unittest.main()
