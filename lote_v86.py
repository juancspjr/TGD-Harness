# -*- coding: utf-8 -*-
"""LOTE F22-Q-V8.6 · traspaso determinista byte-a-byte desde la copia validada.
Uso:
  python -B lote_v86.py --dry-run
  python -B lote_v86.py --apply --target <dir> [--i-have-authorization]
  python -B lote_v86.py --rollback --target <dir> --backup <dir>
Reglas: verifica GSH antes de tocar; backup antes de aplicar; NUNCA escribe en
taller sin --i-have-authorization explicito.
"""
import argparse, hashlib, json, shutil, sqlite3, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(r"C:\Users\juancarlos\TGD")
SRC = ROOT / "sandbox" / "P11"   # copia que paso las pruebas (P11)
GSH_ESPERADO = "c5e8ed8dfe1b3f5328cc1af6e8e6e40c5d477a2e8f53b811267e462d7789d112"
TALLER = ROOT / "taller"

ARCHIVOS = [
 "01_Motor_SSoT/tgd_contract_scan.py",
 "01_Motor_SSoT/tgd_validate.py",
 "01_Motor_SSoT/tgd_pattern_arbiter.py",
 "06_Herramientas_Auditor/tgd_router_intencion.py",
 "06_Herramientas_Auditor/tgd_agents_card.py",
 "06_Herramientas_Auditor/tgd_view_progreso.py",
 "06_Herramientas_Auditor/tgd_domain_runner.py",
 "07_Mecanismos_Dominio/tgd_domain_runner.py",
 "06_Herramientas_Auditor/kit_dominios/tgd_domain_runner.py",
]

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def gsh_de(target):
    db = Path(target) / "02_Base_Datos" / "tgd_core.db"
    if not db.is_file():
        return None
    c = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        r = c.execute("SELECT value FROM ssot_meta WHERE key='GLOBAL_STATE_HASH'").fetchone()
        return r[0] if r else None
    finally:
        c.close()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--rollback", action="store_true")
    ap.add_argument("--target", default=None)
    ap.add_argument("--backup", default=None)
    ap.add_argument("--i-have-authorization", action="store_true")
    args = ap.parse_args()

    if not SRC.is_dir():
        sys.exit(f"ABORT: no existe la copia validada {SRC}")

    plan = []
    for rel in ARCHIVOS:
        s = SRC / rel
        plan.append({"ruta": rel, "sha_origen": sha(s) if s.is_file() else None})

    if args.dry_run:
        print("DRY-RUN · lote F22-Q-V8.6")
        print("GSH esperado:", GSH_ESPERADO)
        for p in plan:
            print(f"  {p['ruta']:55s} sha={p['sha_origen'][:16] if p['sha_origen'] else 'FALTA'}")
        print("\nSecuencia post-apply (por la puerta, con llave de entorno):")
        print("  1) tgd_preflight.py <spec_lote_v86.json>   (impacto declarado + battery_proof)")
        print("  2) tgd_amend.py <spec> --expect-hash <GSH>   (contract_sync en la misma TX + task_upsert de cierre #N)")
        print("  3) hallazgo TEST-F22-Q-V8.5-CS<N> (check 51) -> journal --evaluar")
        print("  4) tgd_generate_views.py -> connections_index -> agents_card --generar -> --check stale --salir -> tgd_manifest.py")
        print("  5) tgd_validate.py x2 (A==B) + tgd_contract_scan.py --verificar")
        print("  ROJOs declarados tras el cierre: OBS-1 (entrega) y PATTERN_SIN_FORMAS (deuda con condicion de cierre).")
        print("Rollback disponible con --rollback --target <dir> --backup <dir>")
        return

    if not args.target:
        sys.exit("ABORT: --apply/--rollback exigen --target")
    target = Path(args.target).resolve()
    if target == TALLER.resolve() and not args.i_have_authorization:
        sys.exit("ABORT: escribir en taller exige la autorizacion explicita del Propietario")

    if args.rollback:
        if not args.backup or not Path(args.backup).is_dir():
            sys.exit("ABORT: --rollback exige --backup con los archivos originales")
        for rel in ARCHIVOS:
            src = Path(args.backup) / rel
            if src.is_file():
                dst = target / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                print("RESTAURADO:", rel)
        print("ROLLBACK OK")
        return

    if args.apply:
        gsh = gsh_de(target)
        if gsh != GSH_ESPERADO:
            sys.exit(f"ABORT: GSH del target {gsh!r} != esperado {GSH_ESPERADO!r} — re-medir antes de aplicar")
        sello = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = ROOT / "custodia" / f"backup_lote_v86_{sello}"
        for rel in ARCHIVOS:
            src = SRC / rel
            dst = target / rel
            if not src.is_file():
                sys.exit(f"ABORT: falta en la copia validada {rel}")
            if not dst.is_file():
                sys.exit(f"ABORT: falta en el target {rel}")
            (backup / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dst, backup / rel)
        for rel in ARCHIVOS:
            shutil.copy2(SRC / rel, target / rel)
            print(f"APLICADO byte-a-byte: {rel}  sha={sha(target/rel)[:16]}")
        print("BACKUP:", backup)
        print("APLICADO. Siguiente: preflight -> amend --expect-hash -> cierre (vistas/tarjeta/manifiesto).")

if __name__ == "__main__":
    main()
