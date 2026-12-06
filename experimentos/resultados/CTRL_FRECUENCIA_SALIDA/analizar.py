"""Resumen de CTRL_FRECUENCIA_SALIDA: enganche de frecuencia, amplitud real y error de decodificacion."""
import json
import os
import sys

import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
out = {}
for caso in ["nominal", "conjunto", "soloC1", "soloC5", "soloR1"]:
    p = os.path.join(D, caso + ".json")
    if not os.path.exists(p):
        continue
    J = json.load(open(p))
    fs = J["fuente_hz"]
    P = [q for r in J["resultados"] for q in r["patrones"]]
    ok = np.array([q["ok"] for q in P])
    amp = np.array([q["amp"] for q in P])
    R = {"lecturas": len(P), "correctas": int(ok.sum()), "fasor_lt_1V": int((amp < 1).sum())}
    for nombre, col in (("salida", -1), ("oculto", -2)):
        M = [q["medidas"][col] for q in P]
        f = np.array([m["f_cz"] for m in M])
        ff = np.array([m["f_fft"] for m in M])
        rel = (f - fs) / fs
        vpp = np.array([m["vpp"] for m in M])
        a05 = np.array([m["amp_f05"] for m in M])
        env = np.array([m["mod_env"] for m in M])
        e1, e5 = np.abs(rel) < 1e-3, np.abs(rel) < 5e-3
        e_estr = np.abs(rel) < 5e-5  # enganche estricto: |df| < 0,05 Hz (nominal: hasta 0,024 Hz)
        r = {"eng_0.1%": int(e1.sum()), "eng_0.5%": int(e5.sum()), "eng_5e-5": int(e_estr.sum()),
             "df_Hz_percentiles_0_10_50_90_100": np.percentile(f - fs, [0, 10, 50, 90, 100]).round(4).tolist(),
             "abs_df_Hz_mediana": float(np.median(np.abs(f - fs))),
             "max_dif_cz_fft_Hz": float(np.nanmax(np.abs(f - ff))),
             "vpp_percentiles": np.percentile(vpp, [0, 10, 50, 90, 100]).round(3).tolist(),
             "vpp_lt_2V": int((vpp < 2).sum()),
             "mod_env_mediana": float(np.median(env)), "mod_env_gt_0.1": int((env > 0.1).sum())}
        if nombre == "salida":
            r["cruce_ok_vs_eng_5e-5"] = {"ok_eng": int((ok & e_estr).sum()), "ok_noeng": int((ok & ~e_estr).sum()),
                                         "mal_eng": int((~ok & e_estr).sum()), "mal_noeng": int((~ok & ~e_estr).sum())}
            r["cruce_ok_vs_eng_0.1%"] = {"ok_eng": int((ok & e1).sum()), "ok_noeng": int((ok & ~e1).sum()),
                                         "mal_eng": int((~ok & e1).sum()), "mal_noeng": int((~ok & ~e1).sum())}
            lo = amp < 1
            r["fasor<1V"] = {"eng_5e-5": int((lo & e_estr).sum()), "noeng": int((lo & ~e_estr).sum()),
                             "vpp_mediana": float(np.median(vpp[lo])) if lo.any() else None,
                             "vpp_lt_2V": int((lo & (vpp < 2)).sum())}
            r["fasor>=1V"] = {"eng_5e-5": int((~lo & e_estr).sum()), "noeng": int((~lo & ~e_estr).sum())}
            r["vpp_mediana_ok_mal"] = [float(np.median(vpp[ok])) if ok.any() else None,
                                       float(np.median(vpp[~ok])) if (~ok).any() else None]
            r["ratio_fasor05_vpp/2_mediana_eng_noeng"] = [
                float(np.median(a05[e_estr] / (vpp[e_estr] / 2))) if e_estr.any() else None,
                float(np.median(a05[~e_estr] / (vpp[~e_estr] / 2))) if (~e_estr).any() else None]
            # errores en lecturas enganchadas: margen de fase
            fase = np.array([q["fase"] for q in P])
            r["mal_eng_fases"] = fase[~ok & e_estr].round(3).tolist()[:40]
        R[nombre] = r
    out[caso] = R
json.dump(out, open(os.path.join(D, "resumen.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
