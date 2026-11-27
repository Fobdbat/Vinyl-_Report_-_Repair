# -*- coding: utf-8 -*-
"""Textos dels informes en castellà ('es') i anglès ('en'), i formats de números."""
from . import dsp

LANGS = (("es", "Castellano"), ("en", "English"))
APP_NAME = "Vinyl Report & Repair"


# ------------------------------------------------------------------ formats
def _dec(lang, s):
    return s.replace(".", ",") if lang == "es" else s


def f1(v, lang="es", unit=""):
    if v is None:
        return "—"
    if v <= dsp.FLOOR_DB + 1:
        return "-inf" + unit
    return _dec(lang, "%.1f" % v) + unit


def fsib(v, lang="es", unit="", none="—"):
    """Sibilància: '—' (o 'none') quan no s'ha detectat cap «s»."""
    if v is None or v <= dsp.FLOOR_DB + 1:
        return none
    return _dec(lang, "%+.1f" % v) + unit if round(v, 1) > 0 else f1(abs(v) if round(v, 1) == 0 else v, lang, unit)


def f2(v, lang="es"):
    if v is None:
        return "—"
    return _dec(lang, "%.2f" % v)


def f2s(v, lang="es"):
    if v is None:
        return "—"
    return _dec(lang, "%+.2f" % v)


def fdur(sec):
    s = int(round(sec))
    return "%d:%02d" % (s // 60, s % 60)


def ftime(sec, lang="es"):
    """Instant amb dècimes, per anar-lo a escoltar: 1:43,5 / 1:43.5."""
    d = int(round(sec * 10))
    return _dec(lang, "%d:%02d.%d" % (d // 600, (d // 10) % 60, d % 10))


def join(lang, items):
    items = list(items)
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + (" y " if lang == "es" else " and ") + items[-1]


def fmt_khz(fs, lang="es"):
    k = fs / 1000.0
    return ("%d" % k) if abs(k - round(k)) < 1e-9 else _dec(lang, "%.1f" % k)


def tr(lang, key):
    return T.get(lang, T["es"]).get(key) or T["es"][key]


def fmt_item(lang, item):
    """Element estructurat (clau, [valors]) -> text. Valors: nombre, text, o (tipus, valor)."""
    key, values = item
    out = []
    for v in values:
        if isinstance(v, tuple):
            kind, x = v
            if kind == "f1":
                out.append(f1(x, lang))
            elif kind == "f2":
                out.append(f2(x, lang))
            elif kind == "f2s":
                out.append(f2s(x, lang))
            elif kind == "times":
                out.append(", ".join(ftime(v, lang) for v in x))
            elif kind == "sib":
                out.append(fsib(x, lang, " dB", tr(lang, "no_sib")))
            elif kind == "t":
                out.append(tr(lang, x))
            else:
                out.append(str(x))
        else:
            out.append(v)
    return tr(lang, key) % tuple(out)


T = {
    "es": {
        # format
        "float_kind": "coma flotante", "int_kind": "entero", "fmt_desc": "%s bit %s / %s kHz",
        # posició
        "pos_last": "el final de cara %s", "pos_penult": "el penúltimo de cara %s",
        "pos_inner": "la zona interior de la cara %s",
        # capçalera per tema
        "h_unreadable": "No se ha podido leer", "h_noclip": "pedir sin clipping", "h_mono": "mono en graves",
        "h_deess_strong": "de-esser marcado", "h_deess": "de-esser", "h_deess_soft": "de-esser suave",
        "h_watch_bass": "vigilar graves", "h_headroom": "headroom", "h_none": "Sin cambios.",
        "h_only_headroom": "Solo headroom.",
        # consells per tema
        "a_unreadable": "El archivo no se ha podido leer (%s). Revisar que sea un WAV válido.",
        "a_clip": "Viene con clipping real de origen (%d muestras en tramos planos): si es posible, pedir una versión "
                  "sin recortar; si no, se puede reconstruir (declip) como mitigación.",
        "a_fs": "Toca fondo de escala en %d muestras sueltas (sin tramos planos).",
        "a_sib_extreme": "Sibilancia muy elevada: la «s» más fuerte (en %s) está a %s dB de la mezcla que la rodea. "
                         "Comprobar escuchando; de-esser marcado si molesta.",
        "a_sib_high": "Sibilancia elevada: la «s» más fuerte (en %s) está a %s dB de la mezcla que la rodea; conviene "
                      "de-esser tras comprobarlo escuchando.",
        "a_sib_mod": "Sibilancia moderada (la «s» más fuerte en %s, a %s dB): comprobar escuchando; de-esser suave si "
                     "molesta.",
        "a_bass_red": "Graves abiertos (corr. %s; Side/Mid %s dB): conviene pasar a mono por debajo de ~%d Hz antes "
                      "de cortar.",
        "a_bass_phase": "Graves fuera de fase (corr. %s; Side/Mid %s dB): pasar a mono por debajo de ~%d Hz antes de "
                        "cortar.",
        "a_bass_yel": "Graves algo anchos (corr. %s; Side/Mid %s dB): vigilar; estrechar por debajo de ~120 Hz si "
                      "hace falta o comprobar en el corte de prueba.",
        "a_nobass": "Prácticamente sin graves por debajo de 150 Hz.",
        "a_inner": "Es %s (diámetro interior), la zona más delicada del disco.",
        "a_crest_red": "Dinámica aplastada (crest %s dB): no se puede recuperar en el premáster.",
        "a_comp": "Máster comprimido (crest %s dB, %s LUFS).",
        "a_overs": "Picos inter-muestra por encima de 0 dBTP (%s dBTP): rebajar y dejar %s dBTP.",
        "a_tp": "Picos reales en %s dBTP: recuperar headroom (%s dBTP).",
        "a_float": "WAV en coma flotante: se entregará en entero (24 bits).",
        "a_clean": "Tema limpio en todos los parámetros.", "a_clean_tp": " Únicamente margen de pico.",
        # resum executiu
        "all_tracks": "los %d temas",
        "s_hr_head": "Falta de headroom en %s.",
        "s_hr_txt": "Picos reales entre %s y %s dBTP. El corte necesita margen; hay que rebajar y dejar los picos "
                    "en -3/-6 dBTP.",
        "s_clip_head": "Clipping real de origen en %s.",
        "s_clip_txt1": "Tramos planos de muestras: ese tema ya viene recortado del máster.",
        "s_clip_txtn": "Tramos planos de muestras: esos temas ya vienen recortados del máster.",
        "s_bass_head": "Graves abiertos en %s.", "s_bass_head_phase": "Graves fuera de fase en %s.",
        "s_bass_head_mixed": "Graves abiertos o fuera de fase en %s.",
        "s_bass_txt": "Correlación por debajo de 150 Hz de %s, con energía Side/Mid de %s dB.",
        "s_bass_need": " Requieren mono en graves antes de cortar.",
        "s_bass_adv": " Conviene pasar los graves a mono antes de cortar.",
        "s_bass_crit": " El caso de %s es crítico por ser final de cara.",
        "s_sib_head": "Sibilancia elevada en %s.",
        "s_sib_red": "La «s» más fuerte, a %s dB de la mezcla que la rodea", "s_sib_less": "; en menor grado en %s",
        "s_sib_end": ". Comprobar escuchando; se doma con de-esser.",
        "s_sib_yel": "Sibilancia moderada: comprobar escuchando; de-esser suave si molesta.",
        "s_comp_head": "Máster maximizado.",
        "s_comp_txt": "Entre %s y %s LUFS integrados, crest de %s a %s dB. La dinámica perdida no se recupera en el "
                      "premáster.",
        "s_float_head": "WAV en coma flotante en %s.",
        "s_float_txt": "No apto para fábrica tal cual: hay que entregarlo en entero (PCM).",
        "s_rates_head": "Frecuencias de muestreo distintas.",
        "s_rates_txt": "Hay temas a %s kHz. Conviene unificar.",
        "s_bad_head": "Archivos ilegibles: %s.", "s_bad_txt": "Revisar los archivos.",
        "lead_red": "El disco no debe enviarse a corte tal cual: se han detectado problemas que conviene resolver en "
                    "un premáster específico de vinilo.",
        "lead_yel": "El disco es cortable con reservas: hay aspectos a vigilar.",
        "lead_ok": "El disco es apto para corte: todos los parámetros están dentro de los valores de referencia.",
        # diagnòstic global
        "g_none": "No hay temas analizables.",
        "g_loud": "Loudness integrado entre %s y %s LUFS y crest de %s a %s dB. ",
        "g_hot": "Es un máster pensado para reproducción digital, no para corte: al cortarlo tan caliente aparece "
                 "distorsión de trazado. ",
        "g_okl": "El nivel es adecuado para corte. ",
        "g_warm": "Varios temas tienen un nivel alto para vinilo (por encima de %s LUFS): puede que haya que "
                  "cortarlos más bajos. ",
        "g_okl_some": "El nivel es adecuado para corte en general, salvo %s, por encima de %s LUFS (hasta %s). ",
        "g_bass_ok": "La mayoría de temas tienen los graves bien centrados. ",
        "g_bass_bad": "Varios temas tienen los graves abiertos o fuera de fase. ",
        "g_bass_wide": "Varios temas tienen los graves abiertos. ",
        "g_tp_all": "El margen de pico afecta a todos los temas.",
        # lliurament
        "d_ideal_h": "Origen ideal.",
        "d_ideal": "Pedir un premáster de vinilo con la fase final de loudness retirada o muy relajada, a 24 bits y "
                   "frecuencia nativa, con picos reales en -3/-6 dBTP y crest > 14 dB.",
        "d_act_hr": "rebajar nivel para recuperar margen de pico", "d_act_mono": "mono en graves en %s",
        "d_act_deess": "de-esser en %s", "d_act_declip": "declip en %s (o pedir copia sin clipping)",
        "d_only_h": "Si solo hay este máster.", "d_reproc": "Reprocesar: ",
        "d_seq_h": "Secuenciación.",
        "d_seq_bad": "Punto delicado: %s al final de cara. Lo resuelven los ajustes propuestos o un cambio de orden.",
        "d_seq_ok": "Correcta en lo esencial: ningún tema problemático cae al final de cara.",
        "d_deliv_h": "Entrega.",
        "d_deliv": "Un WAV por tema, con cabecera, sin normalizar, indicando orden de caras y duraciones.",
        "methodology": "Mediciones: loudness ITU-R BS.1770-4 (LUFS integrado), pico real sobremuestreado x4 (dBTP), "
                       "muestras a fondo de escala y tramos planos (clipping), crest factor (pico/RMS), correlación "
                       "de fase y energía Side/Mid por debajo de 150 Hz (Butterworth 4.º orden), sibilancia (se "
                       "detectan las «s»: ráfagas sin tono de menos de 400 ms con más energía a 5-9 kHz que en el "
                       "cuerpo del sonido de 0,5-4 kHz en el mismo instante; se descartan trompeta, platos y otros "
                       "sonidos con tono o sostenidos; valor de la «s» más fuerte respecto a la mezcla de ±1 s, sin bajar de 10 dB por debajo de las partes "
                       "fuertes del tema).",
        # informe d'anàlisi
        "ar_title": "Informe técnico de premasterizado para vinilo",
        "ar_sub": "Análisis de idoneidad de corte · %d temas · Fuente: %s",
        "ar_sub2": "Fecha: %s  ·  Formato de origen: %s  ·  %s", "side_n": "Cara %s: %d temas",
        "ar_footer": "Informe premasterizado vinilo — análisis de idoneidad de corte",
        "ar_h1": "1. Resumen ejecutivo", "ar_h2": "2. Parámetros por canción", "ar_h3": "3. Diagnóstico global",
        "ar_h4": "4. Qué ajustar en cada canción", "ar_h5": "5. Cómo entregar los WAV para el corte",
        "ar_h6": "6. Puntos a escuchar antes de reparar",
        "ar_pts_intro": "Cada «s» que trataría el de-esser (por encima de %s dB), por canción y en orden. Conviene "
                        "escucharlas antes de reparar; las que no deban corregirse se pueden excluir de la reparación. "
                        "En rojo, las que superan %s dB.",
        "pt1": "1 punto", "ptn": "%d puntos",
        "col_track": "Tema", "col_clip": "Clipping (muestras)", "unreadable": "ilegible", "end_side": " (final cara %s)",
        "lg_red": "problema a corregir", "lg_yel": "a vigilar",
        "ar_refs": "Referencias vinilo: true peak <= %s dBTP (ideal -3/-6) · LUFS <= %s · crest >= %s dB · corr. "
                   "<150 Hz >= %s · Side/Mid <150 Hz < %s dB · «s» más fuerte < %s dB. Clipping: muestras en tramos "
                   "planos (o a fondo de escala). En la zona interior de cada cara (final) los avisos de graves y "
                   "sibilancia suben de nivel.",
        "ch_lufs": "Loudness integrado (LUFS)", "ch_crest": "Rango dinámico (crest, dB)", "ch_target": "objetivo vinilo",
        "ar_end": " Análisis sobre los WAV facilitados.", "page": "Pág. %d",
        # informe de reparació
        "rr_title": "Informe de reparación de premáster para vinilo", "rr_sub": "%d temas · Salida: %s",
        "date": "Fecha: %s", "rr_footer": "Informe de reparación de premáster",
        "v_apto": "APTO PARA FÁBRICA", "v_reservas": "APTO CON RESERVAS", "v_no_apto": "NO APTO",
        "vs_apto": "Apto", "vs_reservas": "Reservas", "vs_no_apto": "No apto",
        "sum_ok": "Los %d temas cumplen los valores de referencia para corte.",
        "sum_res": "Se puede enviar a fábrica: no quedan problemas críticos, pero hay aspectos que el premáster no "
                   "puede corregir (ver reservas).",
        "sum_bad": "Quedan problemas críticos en %s: revisar antes de enviar a fábrica.",
        "rr_h1": "1. Ajustes globales", "rr_hr_h": "Headroom.",
        "rr_hr": "Reducción de nivel uniforme de %s dB para dejar el pico de álbum en %s dBTP (antes %s dBTP; lo "
                 "marca %s). Balance de nivel entre temas intacto.",
        "rr_hr_note": "La reducción solo da margen de pico; no restaura la dinámica que el limitador ya comprimió.",
        "rr_hr_none": "Sin cambio de nivel: el pico de álbum ya estaba en %s dBTP.",
        "rr_fmt_h": "Formato de salida.",
        "rr_fmt": "WAV entero %s bit (%s), frecuencia de muestreo original. Dither TPDF en los temas procesados; "
                  "copia idéntica bit a bit en los que no se tocan.",
        "mode_same": "igual que el original", "mode_24": "24 bits",
        "rr_orig_h": "Originales.", "rr_orig": "No se han modificado. Los archivos reparados están en la carpeta de salida.",
        "rr_h2": "2. Antes / después por tema", "col_verdict": "Veredicto", "before": "antes %s",
        "identical": "copia idéntica",
        "lg_still": "sigue fuera de referencia", "lg_ready": "apto",
        "rr_h3": "3. Qué se ha hecho en cada tema", "done": "Hecho: ", "pending": "No corregido / pendiente: ",
        "file": "Archivo: ",
        "rr_h4": "4. Notas", "rr_declip_h": "Declip (%s).",
        "rr_declip": "Es una reconstrucción/mitigación del clipping de origen: NO recupera el original. Si existe, "
                     "conviene pedir una versión sin recortar.",
        "rr_dyn_h": "Dinámica.",
        "rr_dyn": "El premáster no puede devolver la dinámica que quitó el limitador del máster. La vía que da mejor "
                  "resultado es un premáster sin la fase final de loudness.",
        "rr_test_h": "Antes de fabricar.",
        "rr_test": "Escuchar los temas procesados (pestaña Escucha A/B) y, si es posible, pedir un corte de prueba "
                   "(test pressing).",
        "rr_proc": "Procesado: mono en graves con filtro paso-alto Butterworth de 4.º orden y fase cero solo en el "
                   "canal Side (el Mid no se toca); de-esser de banda partida 5-9 kHz de fase cero, solo sobre las «s» detectadas, con objetivo %s dB; "
                   "declip por interpolación cúbica local (máx. +3 dB sobre el tramo plano); reducción de nivel "
                   "uniforme; dither TPDF a la resolución de salida. Mediciones: ITU-R BS.1770-4, pico real "
                   "sobremuestreado x4.",
        "act_identical": "sin cambios (copia idéntica)", "act_format": "solo conversión de formato",
        "act_none": "sin cambios",
        "d_declip": "declip (%d muestras reconstruidas)", "d_mono": "mono en graves < %d Hz",
        "d_mono_full": "mono en graves < %d Hz (corr. %s -> %s; S/M %s -> %s dB)",
        "d_deess": "de-esser %s (sibilancia %s -> %s)", "no_sib": "sin «s» destacadas",
        "nosib_note": "«—» en sibilancia: no se ha detectado ninguna «s».",
        "n_deess_skip": "%d «s» sin tocar a petición del usuario (%s)",
        "r_sib_kept": "sibilancia mantenida a petición del usuario (%s dB)", "k_strong": "marcado", "k_gentle": "suave",
        "d_headroom": "headroom (%s dB)",
        "n_declip_long": "declip: %d tramos demasiado largos no se han reconstruido",
        "n_clip_off": "clipping de origen sin tratar (declip desactivado)",
        "n_bass_off": "graves anchos sin corregir (mono en graves desactivado)",
        "n_deess_target": "de-esser: no se ha llegado al objetivo (%s dB; máx. 12 dB de reducción)",
        "n_sib_off": "sibilancia alta sin tratar (de-esser desactivado)",
        "n_crest": "dinámica (crest %s dB): no se puede recuperar; lo ideal es un premáster sin limitador",
        "r_clip": "sigue habiendo clipping (%d muestras en tramos planos)", "r_tp": "pico real en %s dBTP",
        "r_bass": "graves abiertos (corr. %s; Side/Mid %s dB)", "r_sib": "sibilancia alta (%s dB)",
        "r_dyn": "dinámica limitada (crest %s dB): no recuperable en el premáster",
        "r_bass_y": "graves algo anchos: comprobar en corte de prueba", "r_sib_y": "sibilancia moderada (%s dB)",
        "r_declip": "declip: reconstrucción/mitigación, no recupera el original",
        # informe de comparació
        "cr_title": "Informe técnico — comparativa de dos versiones",
        "cr_footer": "Comparativa de dos versiones — %s / %s",
        "cr_h1": "1. Conclusión principal", "cr_h2": "2. Archivos analizados", "cr_h3": "3. Resultado de la comparación",
        "col_version": "Versión", "col_file": "Archivo", "col_format": "Formato", "col_duration": "Duración",
        "col_metric": "Métrica",
        "m_lufs": "Loudness integrado (LUFS)", "m_rms": "RMS (dBFS)", "m_peak": "Pico de muestra (dBFS)",
        "m_tp": "Pico real (dBTP)", "m_fs": "Muestras a fondo de escala", "m_clip": "Clipping (muestras en tramos planos)",
        "m_crest": "Crest factor (dB)", "m_corr": "Correlación L/R <150 Hz", "m_sm": "Side/Mid <150 Hz (dB)",
        "m_sib": "Sibilancia, «s» más fuerte (dB)",
        "nt_lag": "Desfase temporal entre fuentes: %s muestras (%s ms)",
        "nt_gain": "Ganancia necesaria para igualar: %s (%s dB)%s", "nt_pol": ", polaridad invertida",
        "nt_res": "Residuo tras la anulación: %s dBFS (%s dB respecto a la señal)",
        "nt_na": "No se ha podido hacer la anulación: frecuencia de muestreo o canales distintos.",
        "nt_ident": "Muestras PCM idénticas (MD5): %s  ·  Archivos byte a byte idénticos: %s", "yes": "SÍ", "no": "NO",
        "nt_box": "TEST DE ANULACIÓN — resultado",
        "ch_lufs2": "Loudness integrado", "ch_crest2": "Rango dinámico (crest)",
        "cr_method": "Metodología: loudness ITU-R BS.1770-4, RMS, pico de muestra y pico real sobremuestreado x4, "
                     "muestras a fondo de escala y tramos planos, crest factor, correlación de fase y Side/Mid por "
                     "debajo de 150 Hz. Test de anulación con alineación temporal por correlación cruzada y ajuste de "
                     "ganancia por mínimos cuadrados; comparación directa de las muestras PCM (MD5) y de los bytes del "
                     "archivo.",
        "c_bytes": "Los dos archivos son idénticos byte a byte: es el mismo máster.",
        "c_bytes_d": "No hay ninguna diferencia de audio ni de cabecera.",
        "c_pcm": "Las muestras de audio son idénticas: es el mismo máster.",
        "c_pcm_d": "Solo cambian la cabecera o los metadatos del archivo.",
        "c_na": "No se pueden anular: frecuencia de muestreo o número de canales distintos.",
        "c_na_d": "Se comparan solo las mediciones.",
        "c_lag": "desfase de %d muestras (%s ms)", "c_nolag": "sin desfase",
        "c_gain": "diferencia de nivel de %s dB", "c_samelevel": "mismo nivel", "c_pol": " y polaridad invertida",
        "c_same": "Es el mismo audio: %s, %s%s.",
        "c_same_d": "Tras alinear y ajustar el nivel, el residuo es %s dBFS (anulación total).",
        "c_quant": "Es el mismo audio: %s, %s%s; solo cambia la cuantización (bits/dither).",
        "c_quant_d": "El residuo queda %s dB por debajo de la señal (%s dBFS), al nivel del ruido de cuantización.",
        "c_similar": "Versiones muy parecidas (%s, %s%s).",
        "c_similar_d": "El residuo queda %s dB por debajo de la señal: procesado ligero (dither, EQ suave o similar).",
        "c_diff": "Son másters distintos (%s, %s%s).",
        "c_diff_d": "El residuo solo queda %s dB por debajo de la señal: hay procesado diferente (nivel, limitación, EQ).",
    },
    "en": {
        "float_kind": "floating point", "int_kind": "integer", "fmt_desc": "%s-bit %s / %s kHz",
        "pos_last": "the last track of side %s", "pos_penult": "the second-to-last track of side %s",
        "pos_inner": "in the inner part of side %s",
        "h_unreadable": "Could not be read", "h_noclip": "request an unclipped version", "h_mono": "mono bass",
        "h_deess_strong": "strong de-essing", "h_deess": "de-essing", "h_deess_soft": "gentle de-essing",
        "h_watch_bass": "watch the low end", "h_headroom": "headroom", "h_none": "No changes.",
        "h_only_headroom": "Headroom only.",
        "a_unreadable": "The file could not be read (%s). Check that it is a valid WAV.",
        "a_clip": "It comes with genuine source clipping (%d samples in flat runs): if possible, request an unclipped "
                  "version; otherwise it can be reconstructed (declip) as a mitigation.",
        "a_fs": "It hits full scale on %d isolated samples (no flat runs).",
        "a_sib_extreme": "Very high sibilance: the loudest 's' (at %s) is at %s dB relative to the surrounding mix. "
                         "Check by ear; strong de-essing if it bothers.",
        "a_sib_high": "High sibilance: the loudest 's' (at %s) is at %s dB relative to the surrounding mix; "
                      "de-essing recommended after checking by ear.",
        "a_sib_mod": "Moderate sibilance (loudest 's' at %s, %s dB): check by ear; gentle de-essing if it bothers.",
        "a_bass_red": "Wide low end (corr. %s; Side/Mid %s dB): mono below ~%d Hz is advisable before cutting.",
        "a_bass_phase": "Out-of-phase low end (corr. %s; Side/Mid %s dB): make it mono below ~%d Hz before cutting.",
        "a_bass_yel": "Slightly wide low end (corr. %s; Side/Mid %s dB): keep an eye on it; narrow below ~120 Hz if "
                      "needed or check it on the test cut.",
        "a_nobass": "Practically no low end below 150 Hz.",
        "a_inner": "It is %s (inner diameter), the most delicate area of the record.",
        "a_crest_red": "Crushed dynamics (crest %s dB): cannot be recovered in the premaster.",
        "a_comp": "Compressed master (crest %s dB, %s LUFS).",
        "a_overs": "Inter-sample peaks above 0 dBTP (%s dBTP): lower the level to %s dBTP.",
        "a_tp": "True peaks at %s dBTP: restore headroom (%s dBTP).",
        "a_float": "Floating-point WAV: it will be delivered as integer (24-bit).",
        "a_clean": "Clean on every parameter.", "a_clean_tp": " Peak headroom only.",
        "all_tracks": "all %d tracks",
        "s_hr_head": "Insufficient headroom on %s.",
        "s_hr_txt": "True peaks between %s and %s dBTP. Cutting needs margin; lower the level so peaks sit at "
                    "-3/-6 dBTP.",
        "s_clip_head": "Genuine source clipping on %s.",
        "s_clip_txt1": "Flat runs of samples: that track is already clipped in the master.",
        "s_clip_txtn": "Flat runs of samples: those tracks are already clipped in the master.",
        "s_bass_head": "Wide low end on %s.", "s_bass_head_phase": "Out-of-phase low end on %s.",
        "s_bass_head_mixed": "Wide or out-of-phase low end on %s.",
        "s_bass_txt": "Correlation below 150 Hz of %s, with Side/Mid energy of %s dB.",
        "s_bass_need": " Mono bass is needed before cutting.",
        "s_bass_adv": " Mono bass before cutting is advisable.",
        "s_bass_crit": " %s is critical because it is at the end of a side.",
        "s_sib_head": "High sibilance on %s.",
        "s_sib_red": "Loudest 's' at %s dB relative to the surrounding mix", "s_sib_less": "; to a lesser extent on %s",
        "s_sib_end": ". Check by ear; de-essing tames it.",
        "s_sib_yel": "Moderate sibilance: check by ear; gentle de-essing if it bothers.",
        "s_comp_head": "Maximised master.",
        "s_comp_txt": "Between %s and %s LUFS integrated, crest from %s to %s dB. Lost dynamics cannot be recovered "
                      "in the premaster.",
        "s_float_head": "Floating-point WAV on %s.",
        "s_float_txt": "Not suitable for the plant as is: it must be delivered as integer PCM.",
        "s_rates_head": "Mixed sample rates.",
        "s_rates_txt": "There are tracks at %s kHz. Better to unify them.",
        "s_bad_head": "Unreadable files: %s.", "s_bad_txt": "Check the files.",
        "lead_red": "The record should not be sent for cutting as is: problems were found that should be fixed in a "
                    "dedicated vinyl premaster.",
        "lead_yel": "The record can be cut with reservations: there are points to watch.",
        "lead_ok": "The record is suitable for cutting: all parameters are within the reference values.",
        "g_none": "No analysable tracks.",
        "g_loud": "Integrated loudness between %s and %s LUFS and crest from %s to %s dB. ",
        "g_hot": "It is a master made for digital playback, not for cutting: cutting it this hot causes tracing "
                 "distortion. ",
        "g_okl": "The level is suitable for cutting. ",
        "g_warm": "Several tracks are hot for vinyl (above %s LUFS): they may have to be cut at a lower level. ",
        "g_okl_some": "The level suits cutting overall, except %s, above %s LUFS (up to %s). ",
        "g_bass_ok": "Most tracks have a well-centred low end. ",
        "g_bass_bad": "Several tracks have a wide or out-of-phase low end. ",
        "g_bass_wide": "Several tracks have a wide low end. ",
        "g_tp_all": "Peak headroom affects every track.",
        "d_ideal_h": "Ideal source.",
        "d_ideal": "Request a vinyl premaster with the final loudness stage removed or much relaxed, at 24-bit and "
                   "native sample rate, with true peaks at -3/-6 dBTP and crest > 14 dB.",
        "d_act_hr": "lower the level to restore peak headroom", "d_act_mono": "mono bass on %s",
        "d_act_deess": "de-essing on %s", "d_act_declip": "declip on %s (or request an unclipped copy)",
        "d_only_h": "If this is the only master available.", "d_reproc": "Reprocess: ",
        "d_seq_h": "Sequencing.",
        "d_seq_bad": "Delicate point: %s at the end of a side. The proposed adjustments or a change of order solve it.",
        "d_seq_ok": "Essentially fine: no problematic track falls at the end of a side.",
        "d_deliv_h": "Delivery.",
        "d_deliv": "One WAV per track, with header, not normalised, stating side order and durations.",
        "methodology": "Measurements: ITU-R BS.1770-4 loudness (integrated LUFS), 4x oversampled true peak (dBTP), "
                       "full-scale samples and flat runs (clipping), crest factor (peak/RMS), phase correlation and "
                       "Side/Mid energy below 150 Hz (4th-order Butterworth), sibilance ('s' events: unpitched bursts "
                       "under 400 ms with more 5-9 kHz energy than the 0.5-4 kHz body at the same instant; trumpet, "
                       "cymbals and other pitched or sustained sounds are excluded; value of the loudest 's' relative "
                       "to the mix within ±1 s, never less than 10 dB below the loud parts of the track).",
        "ar_title": "Vinyl Premastering Technical Report",
        "ar_sub": "Cutting suitability analysis · %d tracks · Source: %s",
        "ar_sub2": "Date: %s  ·  Source format: %s  ·  %s", "side_n": "Side %s: %d tracks",
        "ar_footer": "Vinyl premaster report — cutting suitability analysis",
        "ar_h1": "1. Executive summary", "ar_h2": "2. Per-track parameters", "ar_h3": "3. Overall diagnosis",
        "ar_h4": "4. What to adjust on each track", "ar_h5": "5. How to deliver the WAVs for cutting",
        "ar_h6": "6. Points to listen to before repairing",
        "ar_pts_intro": "Each 's' the de-esser would treat (above %s dB), per track and in order. Listen to them "
                        "before repairing; any that should not be corrected can be excluded from the repair. In red, "
                        "those above %s dB.",
        "pt1": "1 point", "ptn": "%d points",
        "col_track": "Track", "col_clip": "Clipping (samples)", "unreadable": "unreadable", "end_side": " (end of side %s)",
        "lg_red": "problem to fix", "lg_yel": "to watch",
        "ar_refs": "Vinyl references: true peak <= %s dBTP (ideal -3/-6) · LUFS <= %s · crest >= %s dB · corr. "
                   "<150 Hz >= %s · Side/Mid <150 Hz < %s dB · loudest 's' < %s dB. Clipping: samples in flat runs (or "
                   "at full scale). In the inner area of each side (end), low-end and sibilance warnings go up one "
                   "level.",
        "ch_lufs": "Integrated loudness (LUFS)", "ch_crest": "Dynamic range (crest, dB)", "ch_target": "vinyl target",
        "ar_end": " Analysis of the supplied WAVs.", "page": "Page %d",
        "rr_title": "Vinyl Premaster Repair Report", "rr_sub": "%d tracks · Output: %s",
        "date": "Date: %s", "rr_footer": "Vinyl premaster repair report",
        "v_apto": "READY FOR THE PLANT", "v_reservas": "ACCEPTABLE WITH RESERVATIONS", "v_no_apto": "NOT SUITABLE",
        "vs_apto": "Ready", "vs_reservas": "Reservations", "vs_no_apto": "Not suitable",
        "sum_ok": "All %d tracks meet the reference values for cutting.",
        "sum_res": "It can be sent to the plant: no critical problems remain, but there are aspects the premaster "
                   "cannot fix (see reservations).",
        "sum_bad": "Critical problems remain on %s: review before sending to the plant.",
        "rr_h1": "1. Global adjustments", "rr_hr_h": "Headroom.",
        "rr_hr": "Uniform level reduction of %s dB to put the album peak at %s dBTP (before %s dBTP; set by %s). "
                 "Level balance between tracks unchanged.",
        "rr_hr_note": "The reduction only provides peak headroom; it does not restore the dynamics already squashed "
                      "by the limiter.",
        "rr_hr_none": "No level change: the album peak was already at %s dBTP.",
        "rr_fmt_h": "Output format.",
        "rr_fmt": "Integer WAV, %s-bit (%s), original sample rate. TPDF dither on processed tracks; bit-identical "
                  "copy of untouched ones.",
        "mode_same": "same as the original", "mode_24": "24-bit",
        "rr_orig_h": "Originals.", "rr_orig": "Not modified. The repaired files are in the output folder.",
        "rr_h2": "2. Before / after per track", "col_verdict": "Verdict", "before": "before %s",
        "identical": "identical copy",
        "lg_still": "still outside reference", "lg_ready": "ready",
        "rr_h3": "3. What was done on each track", "done": "Done: ", "pending": "Not fixed / pending: ",
        "file": "File: ",
        "rr_h4": "4. Notes", "rr_declip_h": "Declip (%s).",
        "rr_declip": "It is a reconstruction/mitigation of the source clipping: it does NOT recover the original. If "
                     "available, request an unclipped version.",
        "rr_dyn_h": "Dynamics.",
        "rr_dyn": "The premaster cannot give back the dynamics removed by the master's limiter. The best route is a "
                  "premaster without the final loudness stage.",
        "rr_test_h": "Before manufacturing.",
        "rr_test": "Listen to the processed tracks (A/B listening tab) and, if possible, request a test pressing.",
        "rr_proc": "Processing: mono bass with a zero-phase 4th-order Butterworth high-pass on the Side channel only "
                   "(Mid untouched); zero-phase split-band 5-9 kHz de-esser acting only on the detected 's' events, with a %s dB target; declip by local "
                   "cubic interpolation (max. +3 dB above the flat run); uniform level reduction; TPDF dither at the "
                   "output resolution. Measurements: ITU-R BS.1770-4, 4x oversampled true peak.",
        "act_identical": "no changes (identical copy)", "act_format": "format conversion only",
        "act_none": "no changes",
        "d_declip": "declip (%d samples reconstructed)", "d_mono": "mono bass < %d Hz",
        "d_mono_full": "mono bass < %d Hz (corr. %s -> %s; S/M %s -> %s dB)",
        "d_deess": "%s de-essing (sibilance %s -> %s)", "no_sib": "no prominent 's'",
        "nosib_note": "'—' under sibilance: no 's' detected.",
        "n_deess_skip": "%d 's' left untouched on request (%s)",
        "r_sib_kept": "sibilance kept on request (%s dB)", "k_strong": "strong", "k_gentle": "gentle",
        "d_headroom": "headroom (%s dB)",
        "n_declip_long": "declip: %d runs too long were not reconstructed",
        "n_clip_off": "source clipping left untreated (declip disabled)",
        "n_bass_off": "wide low end not fixed (mono bass disabled)",
        "n_deess_target": "de-essing: target not reached (%s dB; max. 12 dB reduction)",
        "n_sib_off": "high sibilance left untreated (de-essing disabled)",
        "n_crest": "dynamics (crest %s dB): cannot be recovered; ideally a premaster without the limiter",
        "r_clip": "clipping still present (%d samples in flat runs)", "r_tp": "true peak at %s dBTP",
        "r_bass": "wide low end (corr. %s; Side/Mid %s dB)", "r_sib": "high sibilance (%s dB)",
        "r_dyn": "limited dynamics (crest %s dB): not recoverable in the premaster",
        "r_bass_y": "slightly wide low end: check on the test cut", "r_sib_y": "moderate sibilance (%s dB)",
        "r_declip": "declip: reconstruction/mitigation, does not recover the original",
        "cr_title": "Technical Report — Comparison of Two Versions",
        "cr_footer": "Comparison of two versions — %s / %s",
        "cr_h1": "1. Main conclusion", "cr_h2": "2. Files analysed", "cr_h3": "3. Comparison results",
        "col_version": "Version", "col_file": "File", "col_format": "Format", "col_duration": "Duration",
        "col_metric": "Metric",
        "m_lufs": "Integrated loudness (LUFS)", "m_rms": "RMS (dBFS)", "m_peak": "Sample peak (dBFS)",
        "m_tp": "True peak (dBTP)", "m_fs": "Full-scale samples", "m_clip": "Clipping (samples in flat runs)",
        "m_crest": "Crest factor (dB)", "m_corr": "L/R correlation <150 Hz", "m_sm": "Side/Mid <150 Hz (dB)",
        "m_sib": "Sibilance, loudest 's' (dB)",
        "nt_lag": "Time offset between sources: %s samples (%s ms)",
        "nt_gain": "Gain needed to match: %s (%s dB)%s", "nt_pol": ", inverted polarity",
        "nt_res": "Residual after nulling: %s dBFS (%s dB relative to the signal)",
        "nt_na": "Null test not possible: different sample rate or channel count.",
        "nt_ident": "Identical PCM samples (MD5): %s  ·  Byte-identical files: %s", "yes": "YES", "no": "NO",
        "nt_box": "NULL TEST — result",
        "ch_lufs2": "Integrated loudness", "ch_crest2": "Dynamic range (crest)",
        "cr_method": "Methodology: ITU-R BS.1770-4 loudness, RMS, sample peak and 4x oversampled true peak, "
                     "full-scale samples and flat runs, crest factor, phase correlation and Side/Mid below 150 Hz. "
                     "Null test with time alignment by cross-correlation and least-squares gain matching; direct "
                     "comparison of the PCM samples (MD5) and of the file bytes.",
        "c_bytes": "The two files are byte-for-byte identical: it is the same master.",
        "c_bytes_d": "There is no difference in audio or header.",
        "c_pcm": "The audio samples are identical: it is the same master.",
        "c_pcm_d": "Only the file header or metadata differ.",
        "c_na": "They cannot be nulled: different sample rate or channel count.",
        "c_na_d": "Only the measurements are compared.",
        "c_lag": "offset of %d samples (%s ms)", "c_nolag": "no offset",
        "c_gain": "level difference of %s dB", "c_samelevel": "same level", "c_pol": " and inverted polarity",
        "c_same": "It is the same audio: %s, %s%s.",
        "c_same_d": "After aligning and matching level, the residual is %s dBFS (complete null).",
        "c_quant": "It is the same audio: %s, %s%s; only the quantisation differs (bit depth/dither).",
        "c_quant_d": "The residual is %s dB below the signal (%s dBFS), at quantisation-noise level.",
        "c_similar": "Very similar versions (%s, %s%s).",
        "c_similar_d": "The residual is %s dB below the signal: light processing (dither, gentle EQ or similar).",
        "c_diff": "They are different masters (%s, %s%s).",
        "c_diff_d": "The residual is only %s dB below the signal: different processing (level, limiting, EQ).",
    },
}
