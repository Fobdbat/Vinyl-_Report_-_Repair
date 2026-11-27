# -*- coding: utf-8 -*-
"""Informes en castellà i anglès, nom del programa i ordre en afegir WAV."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)

from album import make_album  # noqa: E402
from premaster.project import Project  # noqa: E402
from premaster.analysis import analyze, suggested_actions  # noqa: E402
from premaster.repair import run_repair, RepairSettings, default_out_dir  # noqa: E402
from premaster.compare import compare_files  # noqa: E402
from premaster.reports import analysis_report, repair_report, compare_report  # noqa: E402
from premaster.texts import T, APP_NAME  # noqa: E402


class Collect(object):
    """Llenç fals que només recull el text dibuixat."""

    def __init__(self):
        self.texts = []
        self.pages = 0

    def new_page(self):
        self.pages += 1

    def text(self, x, y, s, *a, **k):
        self.texts.append(s)

    def rect(self, *a, **k):
        pass

    def line(self, *a, **k):
        pass

    @property
    def all(self):
        return " ".join(self.texts)


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        files = make_album(os.path.join(cls.d, "disc"), seconds=4.0)
        p = Project()
        for s, fl in files.items():
            p.add_files(s, fl)
        cls.res = analyze(p)
        plan = {t.id: suggested_actions(t, cls.res.limits) for t in cls.res.tracks}
        cls.rr = run_repair(cls.res, plan, RepairSettings(default_out_dir(cls.res)))
        cls.cr = compare_files(files["A"][0], cls.rr.tracks[0].out_path, "Original", "Repaired")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def test_same_keys_in_both_languages(self):
        self.assertEqual(set(T["es"]), set(T["en"]))

    def _render(self, mod, data, lang):
        c = Collect()
        pages = mod.layout(data, c, lang)
        self.assertGreaterEqual(pages, 1)
        return c.all

    def test_analysis_languages(self):
        es = self._render(analysis_report, self.res, "es")
        en = self._render(analysis_report, self.res, "en")
        for s in ("Resumen ejecutivo", "Parámetros por canción", "Fecha:", "Pág. 1"):
            self.assertIn(s, es)
        for s in ("Executive summary", "Per-track parameters", "Date:", "Page 1", "Insufficient headroom"):
            self.assertIn(s, en)
        for s in ("Resumen", "Fecha", "Pág.", "muestras", "graves", "Sibilancia elevada", "Falta de headroom"):
            self.assertNotIn(s, en)
        self.assertIn(APP_NAME, en)
        self.assertIn("-0.0", en)          # punt decimal en anglès
        self.assertIn("-0,0", es)          # coma decimal en castellà
        import re
        self.assertFalse(re.search(r"-\d+,\d", en), "coma decimal en un informe en anglès")

    def test_repair_languages(self):
        es = self._render(repair_report, self.rr, "es")
        en = self._render(repair_report, self.rr, "en")
        self.assertIn("Ajustes globales", es)
        for s in ("Global adjustments", "Before / after per track", "Done:"):
            self.assertIn(s, en)
        for s in ("Ajustes", "Hecho", "antes ", "mono en graves", "sin cambios"):
            self.assertNotIn(s, en)

    def test_points_annex(self):
        from premaster.analysis import review_points
        flagged = [t for t in self.res.good if review_points(t, self.res.limits)]
        self.assertTrue(flagged)
        en = self._render(analysis_report, self.res, "en")
        es = self._render(analysis_report, self.res, "es")
        self.assertIn("6. Points to listen to before repairing", en)
        self.assertIn("6. Puntos a escuchar antes de reparar", es)
        t = flagged[0]
        from premaster.texts import ftime
        self.assertIn(ftime(review_points(t, self.res.limits)[0][0], "en"), en)

    def test_compare_languages(self):
        en = self._render(compare_report, self.cr, "en")
        self.assertIn("Main conclusion", en)
        self.assertIn("NULL TEST", en)
        self.assertNotIn("Conclusión", en)

    def test_pdf_files(self):
        for lang in ("es", "en"):
            for mod, data, name in ((analysis_report, self.res, "a"), (repair_report, self.rr, "r"),
                                    (compare_report, self.cr, "c")):
                path = os.path.join(self.d, "%s_%s.pdf" % (name, lang))
                mod.write_pdf(data, path, lang)
                with open(path, "rb") as f:
                    self.assertTrue(f.read(8).startswith(b"%PDF-1.4"))

    def test_wording_bass_and_diagnosis(self):
        from premaster import analysis as an
        res = self.res
        L = res.limits
        good = res.good
        # Diagnòstic global: un sol tema calent no converteix el disc en «màster per a digital».
        saved = [t.m["lufs"] for t in good]
        try:
            for t in good:
                t.m["lufs"] = -14.0
            good[0].m["lufs"] = -11.0
            en = an.global_diagnosis(res, "en")
            self.assertNotIn("made for digital", en)
            self.assertIn("except %s" % good[0].pos, en)
            for t in good:
                t.m["lufs"] = -7.0
            self.assertIn("made for digital", an.global_diagnosis(res, "en"))
        finally:
            for t, v in zip(good, saved):
                t.m["lufs"] = v
        # Greus: «fora de fase» només amb correlació negativa.
        t = [x for x in good if an.bass_status(x) == 2][0]
        saved = t.m["corr150"]
        try:
            t.m["corr150"] = 0.55
            adv = " ".join(an.track_advice(t, L, "en"))
            self.assertIn("Wide low end", adv)
            self.assertNotIn("phase", adv)
            t.m["corr150"] = -0.4
            self.assertIn("Out-of-phase", " ".join(an.track_advice(t, L, "en")))
        finally:
            t.m["corr150"] = saved

    def test_add_files_appends(self):
        files = sorted(t.path for t in self.res.tracks)
        p = Project()
        p.add_files("A", [files[2], files[0]])              # cara buida: ordre alfabètic
        names = lambda: [os.path.basename(t.path) for t in p.sides["A"]]  # noqa: E731
        first = names()
        self.assertEqual(first, sorted(first))
        p.shift(p.sides["A"][0].id, 1)                      # ordre manual
        manual = names()
        p.add_files("A", [files[3], files[1]])              # els nous van al final, ordenats entre ells
        self.assertEqual(names()[:2], manual)
        self.assertEqual(names()[2:], sorted(os.path.basename(f) for f in (files[3], files[1])))


if __name__ == "__main__":
    unittest.main()
