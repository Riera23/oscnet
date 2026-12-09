"""Correcciones sobre la comparacion de metodos, con las exactitudes por semilla ya guardadas.

1. Intervalos t con la correccion de Nadeau y Bengio (2003): la varianza de la media de las
   diferencias pareadas se multiplica por (1 + J*n_prueba/n_entrenamiento) en lugar de 1,
   porque las particiones de las semillas se solapan.
2. Prueba exacta de Fisher en XOR sobre el numero de semillas con exactitud de prueba 1.
3. Caida relativa de la exactitud con ruido en los pesos y en las entradas.
"""
import json, os, sys
import numpy as np
from scipy import stats

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resultados', 'COMP_METODOS', 'final')
METODOS = ['ep', 'mlp_top', 'mlp_par', 'rl', 'svm', 'ba']


def cargar(prob, met):
    out = {}
    d = os.path.join(RAIZ, prob, met)
    if not os.path.isdir(d):
        return out
    for f in os.listdir(d):
        if f.startswith('s') and f.endswith('.json'):
            out[int(f[1:-5])] = json.load(open(os.path.join(d, f)))
    return out


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(1, run)
    return adj


def nb(dif, n_test, n_train):
    J = len(dif); m = float(np.mean(dif)); v = float(np.var(dif, ddof=1))
    se = np.sqrt((1 / J + n_test / n_train) * v)
    t = m / se if se > 0 else np.inf
    df = J - 1; q = stats.t.ppf(0.975, df)
    p = 2 * stats.t.sf(abs(t), df)
    se0 = np.sqrt(v / J)
    return dict(media=m, ic_nb=[m - q * se, m + q * se], p_nb=p, ic_t=[m - q * se0, m + q * se0],
                factor=float(se / se0) if se0 > 0 else None)


def parte1():
    res = {}
    for prob in ['iris', 'mnist5']:
        ep = cargar(prob, 'ep'); filas = []
        for met in METODOS[1:]:
            o = cargar(prob, met); sem = sorted(set(ep) & set(o))
            dif = np.array([o[s]['acc_prueba'] - ep[s]['acc_prueba'] for s in sem])
            r = nb(dif, ep[sem[0]]['n_prueba'], ep[sem[0]]['n_entrenamiento'])
            r.update(metodo=met, n=len(sem)); filas.append(r)
        ph = holm([f['p_nb'] for f in filas])
        for f, p in zip(filas, ph): f['p_nb_holm'] = float(p)
        res[prob] = filas
    return res


def parte2():
    out = {}
    ep = cargar('xor', 'ep'); k_ep = sum(1 for s in ep.values() if s['acc_prueba'] == 1.0)
    out['ep'] = dict(n=len(ep), perfectas=k_ep)
    for met in METODOS[1:3]:
        o = cargar('xor', met); k = sum(1 for s in o.values() if s['acc_prueba'] == 1.0)
        tabla = [[k_ep, len(ep) - k_ep], [k, len(o) - k]]
        out[met] = dict(n=len(o), perfectas=k, fisher_p=float(stats.fisher_exact(tabla)[1]))
    return out


def parte3():
    res = {}
    for prob in ['xor', 'iris', 'mnist5']:
        res[prob] = {}
        datos = {m: cargar(prob, m) for m in METODOS}
        for tipo, niveles in [('pesos', ['0.05', '0.1', '0.2', '0.4']), ('entradas', ['0.1', '0.2', '0.4', '0.8'])]:
            tab = {}
            for met in METODOS:
                d = datos[met]
                if not d or 'ruido' not in next(iter(d.values())) or not next(iter(d.values()))['ruido']: continue
                tab[met] = {}
                for nv in niveles:
                    caida = []; rel = []; base = []
                    for s, x in d.items():
                        rr = x['ruido']
                        if tipo not in rr or nv not in rr[tipo]: continue
                        a = rr['limpia']; b = float(np.mean(rr[tipo][nv]))
                        caida.append(a - b); rel.append((a - b) / a if a > 0 else 0.0); base.append(a)
                    if caida:
                        tab[met][nv] = dict(base=float(np.mean(base)), caida=float(np.mean(caida)), caida_rel=float(np.mean(rel)), n=len(caida))
            # diferencias pareadas de caida relativa respecto de EP, con Holm por tipo de ruido y problema
            comp = []
            for met in tab:
                if met == 'ep': continue
                for nv in niveles:
                    if nv not in tab[met] or nv not in tab.get('ep', {}): continue
                    ep = datos['ep']; o = datos[met]; sem = sorted(set(ep) & set(o)); dd = []
                    for s in sem:
                        ra = ep[s]['ruido']; rb = o[s]['ruido']
                        fe = (ra['limpia'] - np.mean(ra[tipo][nv])) / ra['limpia']
                        fo = (rb['limpia'] - np.mean(rb[tipo][nv])) / rb['limpia']
                        dd.append(fo - fe)
                    dd = np.array(dd); m = dd.mean(); se = dd.std(ddof=1) / np.sqrt(len(dd)); q = stats.t.ppf(.975, len(dd) - 1)
                    p = stats.ttest_1samp(dd, 0.0).pvalue if dd.std() > 0 else 1.0
                    comp.append(dict(metodo=met, nivel=nv, dif_rel=float(m), ic=[float(m - q * se), float(m + q * se)], p=float(p)))
            ph = holm([c['p'] for c in comp]) if comp else []
            for c, p in zip(comp, ph): c['p_holm'] = float(p)
            res[prob][tipo] = dict(tabla=tab, comparaciones=comp)
    return res


if __name__ == '__main__':
    out = dict(nadeau_bengio=parte1(), fisher_xor=parte2(), ruido_relativo=parte3())
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resultados', 'COMP_METODOS', 'correcciones.json'), 'w'), indent=1, ensure_ascii=False)
    for prob, filas in out['nadeau_bengio'].items():
        print(prob)
        for f in filas:
            print(f"  {f['metodo']:8s} dif={f['media']:.3f} IC_t=[{f['ic_t'][0]:.3f},{f['ic_t'][1]:.3f}] IC_NB=[{f['ic_nb'][0]:.3f},{f['ic_nb'][1]:.3f}] p_NB={f['p_nb']:.2g} Holm={f['p_nb_holm']:.2g} factor={f['factor']:.2f}")
    print(json.dumps(out['fisher_xor']))
