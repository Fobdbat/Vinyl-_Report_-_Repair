# -*- coding: utf-8 -*-
"""Informe de comparació de dues versions (castellà o anglès)."""
import os

from ..compare import conclusion
from ..texts import tr, f1, f2, f2s, fdur, fsib
from .canvas import Doc, PdfCanvas, NAVY, RED, GREEN, MARGIN, CONTENT_W


def title(lang="es"):
    return tr(lang, "cr_title")


def layout(r, c, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    F1 = lambda v: f1(v, lang)  # noqa: E731
    F2 = lambda v: f2(v, lang)  # noqa: E731
    d = Doc(c, T("cr_footer") % (os.path.basename(r.path_a), os.path.basename(r.path_b)), lang)
    d.title(T("cr_title"), ["%s: %s  ·  %s: %s" % (r.label_a, os.path.basename(r.path_a), r.label_b,
                                                   os.path.basename(r.path_b)),
                            T("date") % r.date.strftime("%d/%m/%Y")])
    same = r.identical_bytes or r.identical_pcm or (r.null and r.null["residual_rel_db"] < -75)
    concl, detail = conclusion(r, lang)
    d.h1(T("cr_h1"))
    d.para(concl, size=10.5, bold=True, color=GREEN if same else NAVY, after=4)
    d.para(detail, after=8)

    d.h1(T("cr_h2"))
    cols = [(T("col_version"), 80, "left"), (T("col_file"), 250, "left"), (T("col_format"), 110, "right"),
            (T("col_duration"), 55, "right")]
    rows = []
    for lab, p, i in ((r.label_a, r.path_a, r.info_a), (r.label_b, r.path_b, r.info_b)):
        rows.append([{"text": lab, "bold": True, "color": NAVY}, os.path.basename(p), i.describe(lang),
                     fdur(i.duration)])
    d.table(cols, rows)
    d.gap(6)

    d.h1(T("cr_h3"))
    cols = [(T("col_metric"), 200, "left"), (r.label_a, 140, "right"), (r.label_b, 140, "right")]
    ma, mb = r.m_a, r.m_b

    def row(key, fa, fb, bold=False):
        return [T(key), {"text": fa, "bold": bold}, {"text": fb, "bold": bold}]

    rows = [
        row("m_lufs", F1(ma["lufs"]), F1(mb["lufs"]), True),
        row("m_rms", F1(ma["rms_db"]), F1(mb["rms_db"])),
        row("m_peak", F2(ma["peak_db"]), F2(mb["peak_db"])),
        row("m_tp", F2(ma["tp_db"]), F2(mb["tp_db"]), True),
        row("m_fs", str(ma["fs_samples"]), str(mb["fs_samples"])),
        row("m_clip", str(ma["clipped_samples"]), str(mb["clipped_samples"])),
        row("m_crest", F1(ma["crest_db"]), F1(mb["crest_db"]), True),
        row("m_corr", f2s(ma["corr150"], lang), f2s(mb["corr150"], lang)),
        row("m_sm", F1(ma["sm150"]), F1(mb["sm150"])),
        row("m_sib", fsib(ma["sibilance_db"], lang), fsib(mb["sibilance_db"], lang)),
    ]
    d.table(cols, rows)
    lines = []
    if r.null:
        n = r.null
        lines.append(T("nt_lag") % (n["lag"], F2(n["lag_ms"])))
        gain_abs = ("%.4f" % abs(n["gain"]))
        if lang == "es":
            gain_abs = gain_abs.replace(".", ",")
        lines.append(T("nt_gain") % (gain_abs, F2(n["gain_db"]), T("nt_pol") if n["gain"] < 0 else ""))
        lines.append(T("nt_res") % (F1(n["residual_dbfs"]), F1(n["residual_rel_db"])))
    else:
        lines.append(T("nt_na"))
    lines.append(T("nt_ident") % (T("yes") if r.identical_pcm else T("no"), T("yes") if r.identical_bytes else T("no")))
    d.box(T("nt_box"), lines, RED)

    d.need(150)
    top = d.y
    y1 = d.bars(T("ch_lufs2"), [r.label_a, r.label_b], [ma["lufs"], mb["lufs"]], "LUFS",
                target=-12.0, target_label=T("ch_target"))
    d.y = top
    y2 = d.bars(T("ch_crest2"), [r.label_a, r.label_b], [ma["crest_db"], mb["crest_db"]], "dB",
                target=14.0, target_label=T("ch_target"), x0=MARGIN + CONTENT_W / 2 + 10)
    d.y = min(y1, y2) - 6
    d.note(T("cr_method"))
    return d.finish()


def write_pdf(r, path, lang="es"):
    c = PdfCanvas()
    layout(r, c, lang)
    c.save(path, title(lang))
