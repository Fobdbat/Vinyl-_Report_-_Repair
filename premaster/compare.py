# -*- coding: utf-8 -*-
"""Comparació de dues versions d'un mateix tema (test d'anul·lació)."""
import datetime
import filecmp
import hashlib
import os

import numpy as np

from . import dsp
from .texts import f1, tr
from .audio_io import read_audio


class CompareResult(object):
    pass


def compare_files(path_a, path_b, label_a="Versión A", label_b="Versión B"):
    a, ia = read_audio(path_a)
    b, ib = read_audio(path_b)
    r = CompareResult()
    r.date = datetime.datetime.now()
    r.path_a, r.path_b = path_a, path_b
    r.label_a, r.label_b = label_a, label_b
    r.info_a, r.info_b = ia, ib
    r.m_a = dsp.measure(a, ia.fs, ia.bits, ia.is_float)
    r.m_b = dsp.measure(b, ib.fs, ib.bits, ib.is_float)
    r.same_fs = ia.fs == ib.fs
    r.identical_bytes = os.path.getsize(path_a) == os.path.getsize(path_b) and filecmp.cmp(path_a, path_b, shallow=False)
    r.identical_pcm = a.shape == b.shape and bool(np.array_equal(a, b))
    r.md5_a = hashlib.md5(np.ascontiguousarray(a).tobytes()).hexdigest()
    r.md5_b = hashlib.md5(np.ascontiguousarray(b).tobytes()).hexdigest()
    r.null = dsp.null_test(a, b, ia.fs) if r.same_fs and a.shape[1] == b.shape[1] else None
    r.conclusion, r.detail = conclusion(r)
    return r


def conclusion(r, lang="es"):
    T = lambda k: tr(lang, k)  # noqa: E731
    if r.identical_bytes:
        return T("c_bytes"), T("c_bytes_d")
    if r.identical_pcm:
        return T("c_pcm"), T("c_pcm_d")
    if r.null is None:
        return T("c_na"), T("c_na_d")
    n = r.null
    lag_txt = (T("c_lag") % (n["lag"], f1(n["lag_ms"], lang))) if n["lag"] else T("c_nolag")
    gain_txt = (T("c_gain") % f1(n["gain_db"], lang)) if abs(n["gain_db"]) > 0.01 else T("c_samelevel")
    pol = T("c_pol") if n["gain"] < 0 else ""
    if n["residual_dbfs"] < -120:
        return T("c_same") % (lag_txt, gain_txt, pol), T("c_same_d") % f1(n["residual_dbfs"], lang)
    if n["residual_rel_db"] < -75:
        return (T("c_quant") % (lag_txt, gain_txt, pol),
                T("c_quant_d") % (f1(-n["residual_rel_db"], lang), f1(n["residual_dbfs"], lang)))
    if n["residual_rel_db"] < -40:
        return T("c_similar") % (lag_txt, gain_txt, pol), T("c_similar_d") % f1(-n["residual_rel_db"], lang)
    return T("c_diff") % (lag_txt, gain_txt, pol), T("c_diff_d") % f1(-n["residual_rel_db"], lang)
