import sqlite3, json, hashlib, os
from collections import Counter, defaultdict
from pathlib import Path

c = sqlite3.connect("file:C:/Users/juancarlos/TGD/taller/02_Base_Datos/tgd_core.db?mode=ro", uri=True)
MOTOR = Path(r"C:\Users\juancarlos\TGD\taller\01_Motor_SSoT")
out = {}

# --- PATRON: entrada modulo, salida forma (canonical_shape) con hash == sha archivo
formas = {}
for pid, shape, h, fscs in c.execute(
        "SELECT patron_id, canonical_shape, hash_codigo, first_seen_cs FROM system_patterns "
        "WHERE estado='active' AND hash_codigo IS NOT NULL"):
    formas.setdefault(pid, []).append((shape, h, fscs or 0))
# universo: modulos contratados con al menos una forma activa cuyo hash == sha vivo
mods = []
for (ruta,) in c.execute("SELECT DISTINCT ruta_archivo FROM contracts"):
    p = MOTOR / os.path.basename(ruta)
    if not p.exists():
        continue
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    cand = [(pid, shape, fscs) for pid, lst in formas.items() for shape, hh, fscs in lst if hh == h]
    if cand:
        mods.append((ruta, h, cand))
mods.sort(key=lambda t: min(x[2] for x in t[2]))
corte = int(len(mods) * 0.8)
train, test = mods[:corte], mods[corte:]
freq_pid = Counter()
for _r, _h, cand in train:
    for pid, _s, _f in cand:
        freq_pid[pid] += 1
top_pid = freq_pid.most_common(1)[0][0] if freq_pid else None
top_shape = {}
for pid, lst in formas.items():
    for shape, _h, _f in lst:
        top_shape.setdefault(pid, shape)
mem = {}
for ruta, h, cand in train:
    mem[(os.path.basename(ruta), h)] = {s for _p, s, _f in cand}
def acc_pat(pred):
    ok = 0
    for ruta, h, cand in test:
        gold = {s for _p, s, _f in cand}
        if pred(ruta, h) in gold:
            ok += 1
    return round(ok / len(test), 4) if test else 0
out["patron"] = {"n_modulos": len(mods), "n_test": len(test),
                 "vacio": 0.0,
                 "mas_frecuente": acc_pat(lambda r, h: top_shape.get(top_pid)),
                 "memoria_indice": acc_pat(lambda r, h: next(iter(mem.get((os.path.basename(r), h), set())), None))}

# --- RAZONAMIENTO: predecir tipo_paso siguiente dado el actual (Markov-1) vs mas frecuente
pasos = c.execute("SELECT razon_id, finding_id, tipo_paso FROM audit_reasoning ORDER BY razon_id").fetchall()
findings_orden = []
vistos = set()
seqs = defaultdict(list)
for _rid, fid, tipo in pasos:
    seqs[fid].append(tipo)
    if fid not in vistos:
        vistos.add(fid); findings_orden.append(fid)
corte_f = findings_orden[int(len(findings_orden) * 0.8)]
test_f = set(findings_orden[int(len(findings_orden) * 0.8):])
train_seqs = [seqs[f] for f in findings_orden[:int(len(findings_orden) * 0.8)]]
test_seqs = [seqs[f] for f in findings_orden[int(len(findings_orden) * 0.8):]]
glob = Counter(t for s in train_seqs for t in s)
top_g = glob.most_common(1)[0][0]
trans = defaultdict(Counter)
for s in train_seqs:
    for a, b in zip(s, s[1:]):
        trans[a][b] += 1
def acc_seq(mode):
    ok = n = 0
    for s in test_seqs:
        for a, b in zip(s, s[1:]):
            n += 1
            pred = top_g if mode == "frecuente" else (trans[a].most_common(1)[0][0] if trans.get(a) else top_g)
            ok += int(pred == b)
    return (round(ok / n, 4) if n else 0, n)
out["razonamiento"] = {"n_findings": len(findings_orden), "n_test": len(test_f),
                       "mas_frecuente": acc_seq("frecuente"), "markov1": acc_seq("markov")}

# --- SOLAPE (proxy declarado): pares de changesets aplicados con impacto; etiqueta
# duro si comparten nodo de impacto. Split temporal por changeset_id del segundo.
imp = defaultdict(set)
for cid, nodo in c.execute("SELECT changeset_id, nodo FROM impact_analyses WHERE changeset_id IN "
                           "(SELECT id FROM changesets WHERE estado='aplicado')"):
    imp[cid].add(nodo)
ids = sorted(imp)
corte_i = ids[int(len(ids) * 0.8)]
def pares_de(sub):
    ps = []
    for a, b in zip(sub, sub[1:]):
        ps.append((a, b, bool(imp[a] & imp[b])))
    return ps
train_p = pares_de([i for i in ids if i < corte_i])
test_p = pares_de([i for i in ids if i >= corte_i])
def acc_sol(pred):
    ok = sum(int(pred(a, b) == g) for a, b, g in test_p)
    return (round(ok / len(test_p), 4) if test_p else 0, len(test_p),
            round(sum(1 for _a, _b, g in test_p if g) / len(test_p), 4) if test_p else 0)
train_sol = {(a, b): g for a, b, g in train_p}
out["solape_proxy"] = {"n_ids": len(ids), "n_test_pares": len(test_p),
                       "siempre_disjunto": acc_sol(lambda a, b: False),
                       "memoria_pares": acc_sol(lambda a, b: train_sol.get((a, b), False))}

print(json.dumps(out, ensure_ascii=False, indent=1))
Path(r"C:\Users\juancarlos\TGD\estado\BATOPT_EXP\proto_bench_g.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
