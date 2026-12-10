from pathlib import Path
P = Path(r'C:\Users\juancarlos\TGD\taller\01_Motor_SSoT\tgd_battery.py')
t = P.read_text(encoding='utf-8')
EDITS = [
    # P01: el ok no depende de vs (solo detalle) -> testigo ligero H02
    ('        vc, vs = _validar(copia)\n        return ok and integro,',
     '        vc, vs = _validar(copia, ("H02",))\n        return ok and integro,'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] NEW-01" in vs and "TRIGGER_INVENTORY_MISMATCH" in vs',
     '        vc, vs = _validar(copia, ("NEW-01",))\n        ok = vc != 0 and "[ROJO] NEW-01" in vs and "TRIGGER_INVENTORY_MISMATCH" in vs'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] H01" in vs\n        return ok, (f"editar una vista a mano',
     '        vc, vs = _validar(copia, ("H01",))\n        ok = vc != 0 and "[ROJO] H01" in vs\n        return ok, (f"editar una vista a mano'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] NEW-02" in vs\n        return ok, (f"ataque coordinado',
     '        vc, vs = _validar(copia, ("NEW-02",))\n        ok = vc != 0 and "[ROJO] NEW-02" in vs\n        return ok, (f"ataque coordinado'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] NEW-02" in vs and "MANIFEST_SIGNATURE_INVALID" in vs',
     '        vc, vs = _validar(copia, ("NEW-02",))\n        ok = vc != 0 and "[ROJO] NEW-02" in vs and "MANIFEST_SIGNATURE_INVALID" in vs'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] NEW-01" in vs and "APP_ID_UNSEALED" in vs',
     '        vc, vs = _validar(copia, ("NEW-01",))\n        ok = vc != 0 and "[ROJO] NEW-01" in vs and "APP_ID_UNSEALED" in vs'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] CHECKPOINTS" in vs',
     '        vc, vs = _validar(copia, ("CHECKPOINTS",))\n        ok = vc != 0 and "[ROJO] CHECKPOINTS" in vs'),
    ('        vc, vs = _validar(copia)\n        capa3 = vc != 0 and "[ROJO] H01" in vs',
     '        vc, vs = _validar(copia, ("H01",))\n        capa3 = vc != 0 and "[ROJO] H01" in vs'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "[ROJO] NEW-02" in vs and "INSTRUCCIONES_ANCLA" in vs\n        return ok, (f"reescribir el pliego',
     '        vc, vs = _validar(copia, ("NEW-02",))\n        ok = vc != 0 and "[ROJO] NEW-02" in vs and "INSTRUCCIONES_ANCLA" in vs\n        return ok, (f"reescribir el pliego'),
    ('            vc, vs = _validar(copia)\n            ok = vc != 0 and "[ROJO] NEW-02" in vs and espera in vs',
     '            vc, vs = _validar(copia, ("NEW-02",))\n            ok = vc != 0 and "[ROJO] NEW-02" in vs and espera in vs'),
    ('        vc, vs = _validar(copia)\n        ok = vc != 0 and "VIEW_PUBLICATION_BIJECTION" in vs',
     '        vc, vs = _validar(copia, ("H01",))\n        ok = vc != 0 and "VIEW_PUBLICATION_BIJECTION" in vs'),
]
for o, n in EDITS:
    assert t.count(o) == 1, o[:70]
    t = t.replace(o, n, 1)
P.write_text(t, encoding='utf-8', newline='')
print('slice B edits ok:', len(EDITS))
