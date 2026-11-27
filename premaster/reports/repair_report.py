# -*- coding: utf-8 -*-
"""Informe de reparació: abans/després, què s'ha fet, què no, i veredicte (castellà o anglès)."""
import os

from ..repair import verdict_text, verdict_short, summary_sentence, actions_line, items_text
from ..texts import tr, f1, f2, f2s, fsib
from .canvas import Doc, PdfCanvas, NAVY, RED, GREEN, AMBER, MUTED, TEXT, WHITE, MARGIN, CONTENT_W

V_COLOR = {"apto": GREEN, "reservas": AMBER, "no_apto": RED}
V_STATUS = {"apto": "green", "reservas": "yellow", "no_apto": "red"}


def title(lang="es"):
    return tr(lang, "rr_title")


def layout(rr, c, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    F1 = lambda v: f1(v, lang)  # noqa: E731
    a = rr.analysis
    proj = a.project
    st = rr.settings
    who = " — ".join(x for x in (proj.artist, proj.album) if x)
    sub = []
    if who:
        sub.append(who)
    sub.append(T("rr_sub") % (len(rr.tracks), st.out_dir))
    sub.append(T("date") % rr.date.strftime("%d/%m/%Y %H:%M"))
    d = Doc(c, T("rr_footer") + (" — " + who if who else ""), lang)
    d.title(T("rr_title"), sub)

    # Veredicte
    v = rr.overall()
    d.need(56)
    y = d.y
    c.rect(MARGIN, y - 44, CONTENT_W, 44, V_COLOR[v])
    c.text(MARGIN + 12, y - 20, verdict_text(v, lang), 15, True, WHITE)
    c.text(MARGIN + 12, y - 35, summary_sentence(rr, lang), 8.8, False, WHITE)
    d.y = y - 58

    # 1. Ajustos globals
    d.h1(T("rr_h1"))
    if rr.gain_db < 0:
        who_peak = rr.peak_track.pos if rr.peak_track is not None else "—"
        d.bullet(T("rr_hr_h"), T("rr_hr") % (F1(rr.gain_db), F1(st.tp_target), f2(rr.album_tp_before, lang), who_peak))
        d.bullet("", T("rr_hr_note"))
    else:
        d.bullet(T("rr_hr_h"), T("rr_hr_none") % f2(rr.album_tp_before, lang))
    bits = sorted(set(r.out_bits for r in rr.tracks))
    mode = T("mode_same") if st.out_bits == "same" else T("mode_24")
    d.bullet(T("rr_fmt_h"), T("rr_fmt") % (" / ".join(str(b) for b in bits), mode))
    d.bullet(T("rr_orig_h"), T("rr_orig"))
    d.gap(6)

    # 2. Taula abans/després
    d.h1(T("rr_h2"))
    cols = [("#", 28, "left"), (T("col_track"), 110, "left"), ("True peak (dBTP)", 52, "right"),
            (T("col_clip"), 50, "right"), ("Corr. <150 Hz", 50, "right"), ("Side/Mid <150 Hz", 52, "right"),
            ("Sibil. (dB)", 46, "right"), ("Crest (dB)", 44, "right"), (T("col_verdict"), 63, "center")]

    def ba(before, after, status):
        return {"text": after, "sub": T("before") % before, "status": status if status != "ok" else None,
                "bold": True}

    rows = []
    seps = []
    prev = None
    for r in rr.tracks:
        t, m0, m1, s1 = r.t, r.t.m, r.m_after, r.status_after
        if prev is not None and t.side != prev:
            seps.append(len(rows))
        prev = t.side
        corr0 = f2s(m0["corr150"], lang) if m0["corr150"] is not None else "—"
        corr1 = f2s(m1["corr150"], lang) if m1["corr150"] is not None else "—"
        sm0 = F1(m0["sm150"]) if m0["sm150"] is not None else "—"
        sm1 = F1(m1["sm150"]) if m1["sm150"] is not None else "—"
        rows.append([
            {"text": t.pos, "bold": True, "color": NAVY},
            {"text": t.title, "sub": T("identical") if r.bit_exact else ""},
            ba(f2(m0["tp_db"], lang), f2(m1["tp_db"], lang), s1["tp"]),
            ba(str(m0["clipped_samples"]), str(m1["clipped_samples"]), s1["fs"]),
            ba(corr0, corr1, s1["corr"]),
            ba(sm0, sm1, s1["sm"]),
            ba(fsib(m0["sibilance_db"], lang), fsib(m1["sibilance_db"], lang), s1["sib"]),
            ba(F1(m0["crest_db"]), F1(m1["crest_db"]), s1["crest"]),
            {"text": verdict_short(r.verdict, lang), "status": V_STATUS[r.verdict], "bold": True},
        ])
    d.table(cols, rows, separators=seps)
    d.legend([("red", T("lg_still")), ("yellow", T("lg_yel")), ("green", T("lg_ready"))])
    if any(t.m_after is not None and t.m_after["sibilance_db"] <= -200 for t in rr.tracks):
        d.note(T("nosib_note"))
    d.gap(8)

    # 3. Detall
    d.h1(T("rr_h3"))
    for r in rr.tracks:
        t = r.t
        d.need(30)
        d.runs([("%s · %s" % (t.pos, t.title), True, NAVY), (u"—", False, MUTED),
                (verdict_short(r.verdict, lang), True, V_COLOR[r.verdict])], size=9.5)
        d.runs([(T("done"), True, TEXT), (actions_line(r, lang) + ".", False, TEXT)], size=9, indent=10)
        pend = items_text(r.not_done, lang)
        if pend:
            d.runs([(T("pending"), True, RED if r.verdict == "no_apto" else AMBER),
                    ("; ".join(pend) + ".", False, TEXT)], size=9, indent=10)
        d.runs([(T("file"), True, MUTED), (os.path.basename(r.out_path or ""), False, MUTED)], size=8, indent=10)
        d.gap(5)

    # 4. Notes
    d.h1(T("rr_h4"))
    if any(r.declip_fixed for r in rr.tracks):
        who = ", ".join(r.t.pos for r in rr.tracks if r.declip_fixed)
        d.bullet(T("rr_declip_h") % who, T("rr_declip"))
    if any(r.status_after.get("crest") != "ok" for r in rr.tracks):
        d.bullet(T("rr_dyn_h"), T("rr_dyn"))
    d.bullet(T("rr_test_h"), T("rr_test"))
    d.gap(8)
    d.note(T("rr_proc") % F1(st.deess_target))
    return d.finish()


def write_pdf(rr, path, lang="es"):
    c = PdfCanvas()
    layout(rr, c, lang)
    c.save(path, title(lang))
