# -*- coding: utf-8 -*-
"""Anàlisi d'idoneïtat de tall: mesures, classificació per llindars, posició a la cara
i textos del diagnòstic (en castellà, per als informes)."""
import datetime
import os

from . import dsp
from .audio_io import read_audio

DEFAULT_LIMITS = {
    "tp_red": -1.0, "tp_yellow": -3.0,         # pic real (dBTP): per sobre -> problema
    "lufs_red": -9.0, "lufs_yellow": -12.0,    # loudness integrat (LUFS): per sobre -> problema
    "crest_red": 10.0, "crest_yellow": 14.0,   # crest (dB): per sota -> problema
    "corr_red": 0.60, "corr_yellow": 0.75,     # correlació L/R < 150 Hz: per sota -> problema
    "sm_red": -6.0, "sm_yellow": -8.0,         # Side/Mid < 150 Hz (dB): per sobre -> problema
    "sib_red": -3.0, "sib_yellow": -7.0,       # sibilància 5-9 kHz (dB): per sobre -> problema
    "inner_zone": 0.60,                        # fracció de la cara a partir de la qual és «zona interior»
    "tp_target": -3.0,                         # objectiu de headroom (dBTP)
    "deess_target": -9.0,                      # objectiu del de-esser (dB)
    "bass_fc": 150.0,                          # tall del mono en graves (Hz)
}

RANK = {"ok": 0, "yellow": 1, "red": 2}
METRICS = ("lufs", "tp", "fs", "crest", "corr", "sm", "sib")


# ------------------------------------------------------------------ format
from .texts import f1, f2, f2s, fdur, ftime, join, tr, fmt_khz as _khz  # noqa: E402,F401


def join_es(items):
    return join("es", items)


# ------------------------------------------------------------------ resultat
class TrackResult(object):
    def __init__(self, item, side, index, n_side):
        self.item = item
        self.id = item.id
        self.path = item.path
        self.title = item.title
        self.side = side
        self.index = index
        self.pos = "%s%02d" % (side, index + 1)
        self.is_last = index == n_side - 1
        self.is_penultimate = index == n_side - 2
        self.inner = False
        self.info = None
        self.m = None
        self.error = None
        self.status = {}
        self.escalated = set()

    @property
    def ok(self):
        return self.m is not None

    def worst(self):
        return max([RANK[s] for s in self.status.values()] or [0])

    def position_text(self, lang="es"):
        if self.is_last:
            return tr(lang, "pos_last") % self.side
        if self.is_penultimate:
            return tr(lang, "pos_penult") % self.side
        return tr(lang, "pos_inner") % self.side


def classify(m, limits, inner):
    L = limits
    st = {}
    tp = m["tp_db"]
    st["tp"] = "red" if tp > L["tp_red"] else ("yellow" if tp > L["tp_yellow"] else "ok")
    lufs = m["lufs"]
    st["lufs"] = "red" if lufs > L["lufs_red"] else ("yellow" if lufs > L["lufs_yellow"] else "ok")
    cr = m["crest_db"]
    st["crest"] = "red" if cr < L["crest_red"] else ("yellow" if cr < L["crest_yellow"] else "ok")
    st["fs"] = "red" if m["clipped_samples"] > 0 else ("yellow" if m["fs_samples"] > 0 else "ok")
    corr, sm = m["corr150"], m["sm150"]
    st["corr"] = "ok" if corr is None else ("red" if corr < L["corr_red"] else
                                            ("yellow" if corr < L["corr_yellow"] else "ok"))
    st["sm"] = "ok" if sm is None else ("red" if sm >= L["sm_red"] else ("yellow" if sm >= L["sm_yellow"] else "ok"))
    sib = m["sibilance_db"]
    st["sib"] = "red" if sib > L["sib_red"] else ("yellow" if sib > L["sib_yellow"] else "ok")
    escalated = set()
    if inner:
        for k in ("corr", "sm", "sib"):
            if st[k] == "yellow":
                st[k] = "red"
                escalated.add(k)
    return st, escalated


def bass_status(t):
    return max(RANK[t.status.get("corr", "ok")], RANK[t.status.get("sm", "ok")])


def out_of_phase(t):
    """Fora de fase només amb correlació negativa; si no, són greus oberts (amples)."""
    c = t.m.get("corr150") if t.ok else None
    return c is not None and c < 0.0


def sib_points(t, target_db):
    """Les «s» que tractaria el de-esser (per sobre de l'objectiu), en ordre de temps: [(s, dB)]."""
    if not t.ok:
        return []
    return [(tt, db) for tt, db in t.m.get("sib_events", []) if db > target_db]


def review_points(t, limits):
    """Punts a escoltar abans de reparar: només als temes on es proposa de-esser."""
    if not t.ok or RANK[t.status["sib"]] < 1:
        return []
    return sib_points(t, limits["deess_target"])


def suggested_actions(t, limits):
    """Proposta de reparació per defecte (editable a la interfície)."""
    if not t.ok:
        return {"declip": False, "bass_mono": False, "deess": False}
    return {
        "declip": t.m["clipped_samples"] > 0,
        "bass_mono": bass_status(t) == 2,
        "deess": RANK[t.status["sib"]] >= 1,
    }


# ------------------------------------------------------------------ anàlisi
class AnalysisResult(object):
    def __init__(self, project, limits):
        self.project = project
        self.limits = dict(limits)
        self.tracks = []
        self.date = datetime.datetime.now()

    @property
    def good(self):
        return [t for t in self.tracks if t.ok]

    def side_tracks(self, side):
        return [t for t in self.tracks if t.side == side]

    def source_folder(self):
        paths = [t.path for t in self.tracks]
        return os.path.basename(os.path.dirname(paths[0])) if paths else ""

    def formats(self, lang="es"):
        fm = []
        for t in self.good:
            d = t.info.describe(lang)
            if d not in fm:
                fm.append(d)
        return fm


def analyze(project, limits=None, progress=None, cancelled=None):
    limits = dict(DEFAULT_LIMITS, **(limits or {}))
    res = AnalysisResult(project, limits)
    items = list(project.all())
    total = len(items)
    for k, (side, i, item) in enumerate(items):
        if cancelled and cancelled():
            break
        n_side = len(project.sides[side])
        t = TrackResult(item, side, i, n_side)
        if progress:
            progress(k, total, "%s %s" % (t.pos, t.title))
        try:
            x, info = read_audio(item.path)
            t.info = info
            t.m = dsp.measure(x, info.fs, info.bits, info.is_float)
            del x
        except Exception as exc:  # fitxer il·legible
            t.error = str(exc)
        res.tracks.append(t)
    reclassify(res, limits)
    if progress:
        progress(total, total, "")
    return res


def reclassify(res, limits):
    """Torna a aplicar llindars i zona interior sense tornar a mesurar."""
    res.limits = dict(DEFAULT_LIMITS, **limits)
    for side in res.project.names():
        st = res.side_tracks(side)
        total_s = sum(t.m["duration"] for t in st if t.ok) or 1.0
        acc = 0.0
        for t in st:
            d = t.m["duration"] if t.ok else 0.0
            mid = (acc + d / 2.0) / total_s
            t.inner = t.is_last or mid >= res.limits["inner_zone"]
            acc += d
    for t in res.tracks:
        if t.ok:
            t.status, t.escalated = classify(t.m, res.limits, t.inner)


# ------------------------------------------------------------------ textos
def track_heading(t, limits, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    if not t.ok:
        return T("h_unreadable")
    parts = []
    if t.status["fs"] == "red":
        parts.append(T("h_noclip"))
    b = bass_status(t)
    if b == 2:
        parts.append(T("h_mono"))
    if t.status["sib"] == "red":
        parts.append(T("h_deess_strong") if t.m["sibilance_db"] > limits["sib_red"] else T("h_deess"))
    elif t.status["sib"] == "yellow":
        parts.append(T("h_deess_soft"))
    if b == 1:
        parts.append(T("h_watch_bass"))
    if t.m["tp_db"] > limits["tp_target"]:
        parts.append(T("h_headroom"))
    if not parts:
        return T("h_none")
    if parts == [T("h_headroom")]:
        return T("h_only_headroom")
    s = " + ".join(parts)
    return s[0].upper() + s[1:] + "."


def track_advice(t, limits, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    F1 = lambda v: f1(v, lang)  # noqa: E731
    if not t.ok:
        return [T("a_unreadable") % t.error]
    m = t.m
    st = t.status
    out = []   # (codi, text)
    if st["fs"] == "red":
        out.append(("clip", T("a_clip") % m["clipped_samples"]))
    elif st["fs"] == "yellow":
        out.append(("fs", T("a_fs") % m["fs_samples"]))
    when = ftime(m["sib_time"], lang) if m.get("sib_time") is not None else "—"
    if st["sib"] == "red":
        key = "a_sib_extreme" if m["sibilance_db"] > limits["sib_red"] else "a_sib_high"
        out.append(("sib", T(key) % (when, F1(m["sibilance_db"]))))
    elif st["sib"] == "yellow":
        out.append(("sib", T("a_sib_mod") % (when, F1(m["sibilance_db"]))))
    b = bass_status(t)
    if b == 2:
        key = "a_bass_phase" if out_of_phase(t) else "a_bass_red"
        out.append(("bass", T(key) % (f2s(m["corr150"], lang), F1(m["sm150"]), int(limits["bass_fc"]))))
    elif b == 1:
        out.append(("bass", T("a_bass_yel") % (f2s(m["corr150"], lang), F1(m["sm150"]))))
    elif m["corr150"] is None:
        out.append(("nobass", T("a_nobass")))
    if t.inner and (b >= 1 or RANK[st["sib"]] >= 1):
        out.append(("inner", T("a_inner") % t.position_text(lang)))
    if st["crest"] == "red":
        out.append(("crest", T("a_crest_red") % F1(m["crest_db"])))
    elif st["crest"] == "yellow" and st["lufs"] != "ok":
        out.append(("crest", T("a_comp") % (F1(m["crest_db"]), F1(m["lufs"]))))
    if m["tp_db"] > 0:
        out.append(("tp", T("a_overs") % (f2(m["tp_db"], lang), F1(limits["tp_target"]))))
    elif m["tp_db"] > limits["tp_target"]:
        out.append(("tp", T("a_tp") % (f2(m["tp_db"], lang), F1(limits["tp_target"]))))
    if t.info.is_float:
        out.append(("float", T("a_float")))
    codes = set(c for c, _ in out)
    if not out or codes == {"tp"}:
        return [T("a_clean") + (T("a_clean_tp") if out else "")]
    return [txt for _, txt in out]


def executive_summary(res, lang="es"):
    """(frase inicial, [(títol, text)])"""
    T = lambda k: tr(lang, k)  # noqa: E731
    F1 = lambda v: f1(v, lang)  # noqa: E731
    J = lambda xs: join(lang, xs)  # noqa: E731
    L = res.limits
    good = res.good
    reds = [t for t in good if t.worst() == 2]
    yellows = [t for t in good if t.worst() == 1]
    bullets = []
    hr = [t for t in good if t.m["tp_db"] > L["tp_red"]]
    if hr:
        lo = min(t.m["tp_db"] for t in hr)
        hi = max(t.m["tp_db"] for t in hr)
        who = (T("all_tracks") % len(good)) if len(hr) == len(good) else J(t.pos for t in hr)
        bullets.append((T("s_hr_head") % who, T("s_hr_txt") % (f2(lo, lang), f2(hi, lang))))
    cl = [t for t in good if t.status["fs"] == "red"]
    if cl:
        bullets.append((T("s_clip_head") % J(t.pos for t in cl), T("s_clip_txt1") if len(cl) == 1 else T("s_clip_txtn")))
    bass = [t for t in good if bass_status(t) == 2]
    if bass:
        phase = [t for t in bass if out_of_phase(t)]
        txt = T("s_bass_txt") % (J(f2s(t.m["corr150"], lang) for t in bass), J(F1(t.m["sm150"]) for t in bass))
        txt += T("s_bass_need") if phase else T("s_bass_adv")
        crit = [t for t in bass if t.is_last]
        if crit:
            txt += T("s_bass_crit") % J(t.pos for t in crit)
        head = "s_bass_head_phase" if len(phase) == len(bass) else ("s_bass_head_mixed" if phase else "s_bass_head")
        bullets.append((T(head) % J(t.pos for t in bass), txt))
    sib_r = [t for t in good if t.status["sib"] == "red"]
    sib_y = [t for t in good if t.status["sib"] == "yellow"]
    if sib_r or sib_y:
        head = T("s_sib_head") % J(t.pos for t in (sib_r or sib_y))
        if sib_r:
            txt = T("s_sib_red") % J(F1(t.m["sibilance_db"]) for t in sib_r)
            if sib_y:
                txt += T("s_sib_less") % J(t.pos for t in sib_y)
            txt += T("s_sib_end")
        else:
            txt = T("s_sib_yel")
        bullets.append((head, txt))
    comp = [t for t in good if t.status["lufs"] != "ok" or t.status["crest"] == "red"]
    if comp and len(comp) >= max(1, len(good) // 2):
        bullets.append((T("s_comp_head"), T("s_comp_txt") % (
            F1(min(t.m["lufs"] for t in good)), F1(max(t.m["lufs"] for t in good)),
            F1(min(t.m["crest_db"] for t in good)), F1(max(t.m["crest_db"] for t in good)))))
    fl = [t for t in good if t.info.is_float]
    if fl:
        bullets.append((T("s_float_head") % J(t.pos for t in fl), T("s_float_txt")))
    rates = sorted(set(t.info.fs for t in good))
    if len(rates) > 1:
        bullets.append((T("s_rates_head"), T("s_rates_txt") % J(_khz(r, lang) for r in rates)))
    bad = [t for t in res.tracks if not t.ok]
    if bad:
        bullets.append((T("s_bad_head") % J(t.pos for t in bad), T("s_bad_txt")))
    if reds:
        lead = T("lead_red")
    elif yellows:
        lead = T("lead_yel")
    else:
        lead = T("lead_ok")
    return lead, bullets


def global_diagnosis(res, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    F1 = lambda v: f1(v, lang)  # noqa: E731
    good = res.good
    if not good:
        return T("g_none")
    L = res.limits
    s = T("g_loud") % (F1(min(t.m["lufs"] for t in good)), F1(max(t.m["lufs"] for t in good)),
                       F1(min(t.m["crest_db"] for t in good)), F1(max(t.m["crest_db"] for t in good)))
    # El to del diagnòstic depèn de quants temes són calents, no d'un de sol.
    hot_red = [t for t in good if t.m["lufs"] > L["lufs_red"]]
    hot = [t for t in good if t.m["lufs"] > L["lufs_yellow"]]
    if len(hot_red) * 2 >= len(good):
        s += T("g_hot")
    elif len(hot) * 2 >= len(good):
        s += T("g_warm") % F1(L["lufs_yellow"])
    elif hot:
        s += T("g_okl_some") % (join(lang, [t.pos for t in hot]), F1(L["lufs_yellow"]),
                                F1(max(t.m["lufs"] for t in hot)))
    else:
        s += T("g_okl")
    ok_bass = [t for t in good if bass_status(t) == 0]
    if len(ok_bass) >= len(good) * 2 / 3.0:
        s += T("g_bass_ok")
    else:
        s += T("g_bass_bad") if any(out_of_phase(t) for t in good) else T("g_bass_wide")
    if all(t.m["tp_db"] > L["tp_red"] for t in good):
        s += T("g_tp_all")
    return s.strip()


def delivery_notes(res, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    J = lambda xs: join(lang, xs)  # noqa: E731
    L = res.limits
    good = res.good
    notes = [(T("d_ideal_h"), T("d_ideal"))]
    acts = []
    if any(t.m["tp_db"] > L["tp_target"] for t in good):
        acts.append(T("d_act_hr"))
    bass = [t.pos for t in good if bass_status(t) == 2]
    if bass:
        acts.append(T("d_act_mono") % J(bass))
    sib = [t.pos for t in good if RANK[t.status["sib"]] >= 1]
    if sib:
        acts.append(T("d_act_deess") % J(sib))
    cl = [t.pos for t in good if t.status["fs"] == "red"]
    if cl:
        acts.append(T("d_act_declip") % J(cl))
    if acts:
        notes.append((T("d_only_h"), T("d_reproc") + "; ".join(acts) + "."))
    ends = [t for t in good if t.is_last and (bass_status(t) >= 1 or RANK[t.status["sib"]] >= 1)]
    if ends:
        notes.append((T("d_seq_h"), T("d_seq_bad") % J(t.pos for t in ends)))
    else:
        notes.append((T("d_seq_h"), T("d_seq_ok")))
    notes.append((T("d_deliv_h"), T("d_deliv")))
    return notes


def methodology(lang="es"):
    return tr(lang, "methodology")


METHODOLOGY = methodology("es")
