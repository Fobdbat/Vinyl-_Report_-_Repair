# -*- coding: utf-8 -*-
"""Informe inicial d'idoneïtat de tall (castellà o anglès)."""
from ..analysis import (executive_summary, global_diagnosis, delivery_notes, track_heading, track_advice,
                        methodology, review_points)
from ..texts import tr, f1, f2, f2s, fdur, fsib, ftime
from .canvas import Doc, PdfCanvas, RED, GREEN, NAVY, MUTED, TEXT, MARGIN, CONTENT_W


def _cell(text, status="ok", bold=False):
    return {"text": text, "status": status if status != "ok" else None, "bold": bold}


def title(lang="es"):
    return tr(lang, "ar_title")


def layout(res, c, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    F1 = lambda v: f1(v, lang)  # noqa: E731
    good = res.good
    n = len(res.tracks)
    proj = res.project
    sides = [s for s in proj.names() if res.side_tracks(s)]
    who = " — ".join(x for x in (proj.artist, proj.album) if x)
    sub = []
    if who:
        sub.append(who)
    sub.append(T("ar_sub") % (n, res.source_folder() or "—"))
    fm = res.formats(lang)
    sub.append(T("ar_sub2") % (res.date.strftime("%d/%m/%Y"), ", ".join(fm) if fm else "—",
                               " · ".join(T("side_n") % (s, len(res.side_tracks(s))) for s in sides)))
    d = Doc(c, T("ar_footer") + (" — " + who if who else ""), lang)
    d.title(T("ar_title"), sub)

    # 1. Resum
    d.h1(T("ar_h1"))
    lead, bullets = executive_summary(res, lang)
    d.para(lead, size=10, bold=True, color=NAVY, after=6)
    for head, txt in bullets:
        d.bullet(head, txt)
    d.gap(6)

    # 2. Taula
    d.h1(T("ar_h2"))
    L = res.limits
    cols = [("#", 28, "left"), (T("col_track"), 128, "left"), ("Dur.", 32, "right"), ("LUFS", 36, "right"),
            ("True peak (dBTP)", 44, "right"), (T("col_clip"), 46, "right"), ("Crest (dB)", 36, "right"),
            ("Corr. <150 Hz", 42, "right"), ("Side/Mid <150 Hz", 46, "right"), ("Sibil. (dB)", 40, "right")]
    rows = []
    seps = []
    prev = None
    for t in res.tracks:
        if prev is not None and t.side != prev:
            seps.append(len(rows))
        prev = t.side
        if not t.ok:
            rows.append([_cell(t.pos, bold=True), t.title, "—", "—", "—", "—", "—", "—", "—",
                         _cell(T("unreadable"), "red")])
            continue
        m, st = t.m, t.status
        clip_txt = str(m["clipped_samples"]) if m["clipped_samples"] else str(m["fs_samples"])
        title_txt = t.title + (T("end_side") % t.side if t.is_last else "")
        rows.append([
            {"text": t.pos, "bold": True, "color": NAVY},
            title_txt,
            fdur(m["duration"]),
            _cell(F1(m["lufs"]), st["lufs"]),
            _cell(f2(m["tp_db"], lang), st["tp"]),
            _cell(clip_txt, st["fs"]),
            _cell(F1(m["crest_db"]), st["crest"]),
            _cell(f2s(m["corr150"], lang) if m["corr150"] is not None else "—", st["corr"]),
            _cell(F1(m["sm150"]) if m["sm150"] is not None else "—", st["sm"]),
            _cell(fsib(m["sibilance_db"], lang), st["sib"]),
        ])
    d.table(cols, rows, separators=seps)
    d.legend([("red", T("lg_red")), ("yellow", T("lg_yel"))])
    d.note(T("ar_refs") % (F1(L["tp_red"]), F1(L["lufs_yellow"]), F1(L["crest_yellow"]), f2s(L["corr_yellow"], lang),
                           F1(L["sm_yellow"]), F1(L["sib_yellow"])))
    if any(t.m["sibilance_db"] <= -200 for t in good):
        d.note(T("nosib_note"))
    d.gap(10)

    # Gràfics
    if good:
        d.need(150)
        top = d.y
        labels = [t.pos for t in good]
        y1 = d.bars(T("ch_lufs"), labels, [t.m["lufs"] for t in good], "LUFS",
                    target=L["lufs_yellow"], target_label=T("ch_target"))
        d.y = top
        y2 = d.bars(T("ch_crest"), labels, [t.m["crest_db"] for t in good], "dB",
                    target=L["crest_yellow"], target_label=T("ch_target"), x0=MARGIN + CONTENT_W / 2 + 10)
        d.y = min(y1, y2) - 4

    # 3. Diagnòstic global
    d.h1(T("ar_h3"))
    d.para(global_diagnosis(res, lang))
    d.gap(4)

    # 4. Per tema
    d.h1(T("ar_h4"))
    for t in res.tracks:
        head = track_heading(t, L, lang)
        ok = head == T("h_none")
        d.need(30)
        d.runs([("%s · %s" % (t.pos, t.title), True, NAVY), (u"—", False, MUTED),
                (head, True, GREEN if ok else RED)], size=9.5)
        d.para(" ".join(track_advice(t, L, lang)), size=9, after=6)

    # 5. Lliurament
    d.h1(T("ar_h5"))
    for head, txt in delivery_notes(res, lang):
        d.bullet(head, txt)
    d.gap(4)

    # 6. Punts a escoltar abans de reparar (només si n'hi ha)
    pts = [(t, review_points(t, L)) for t in good]
    pts = [(t, p) for t, p in pts if p]
    if pts:
        d.h1(T("ar_h6"))
        d.para(T("ar_pts_intro") % (F1(L["deess_target"]), F1(L["sib_red"])), size=9)
        for t, p in pts:
            d.need(28)
            cnt = T("pt1") if len(p) == 1 else T("ptn") % len(p)
            d.runs([("%s · %s" % (t.pos, t.title), True, NAVY), (u"— " + cnt, False, MUTED)], size=9.5)
            runs = []
            for k, (tt, db) in enumerate(p):
                strong = db > L["sib_red"]
                txt = u"%s\u00a0(%s)" % (ftime(tt, lang), fsib(db, lang))
                runs.append((txt + (u" ·" if k < len(p) - 1 else ""), strong, RED if strong else TEXT))
            d.runs(runs, size=8.8, indent=10, lead=12)
            d.gap(4)
    d.gap(4)
    d.note(methodology(lang) + T("ar_end"))
    return d.finish()


def write_pdf(res, path, lang="es"):
    c = PdfCanvas()
    layout(res, c, lang)
    c.save(path, title(lang))
