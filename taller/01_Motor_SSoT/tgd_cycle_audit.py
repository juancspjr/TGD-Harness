#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Cabecera de conexiones: sqlite3 -> audit_sessions/audit_findings/audit_reasoning.
"""Auditoría prospectiva del runner: hallazgo + ≥4 razonamientos por tarea."""
import json
import re
from pathlib import Path

import tgd_common as C
import tgd_audit as _aud

RAIZ = Path(__file__).resolve().parents[2]


def registrar_auditoria_ciclo(ciclo, unidades, pago, gsh_antes, gsh_despues,
                              validacion=None):
    """Registra ≥4 razonamientos por unidad del runner, con task_id canónico.

    Idempotente: si el hallazgo ya existe, comprueba sus filas y no duplica.
    La evidencia es el proof declarado por la unidad; no se fabrica una salida.
    """
    salidas = []
    for unidad in unidades:
        task_id = unidad.get("task_id") or unidad["id"]
        finding_id = f"CICLO-{int(ciclo)}-{task_id}"
        cn = C.connect(readonly=True)
        try:
            previo = cn.execute("SELECT session_id FROM audit_findings WHERE finding_id=?",
                                (finding_id,)).fetchone()
            if previo:
                n = cn.execute(
                    "SELECT COUNT(*) FROM audit_reasoning WHERE finding_id=? "
                    "AND json_valid(referencia) "
                    "AND json_extract(referencia,'$.task_id')=?",
                    (finding_id, task_id)).fetchone()[0]
                if n < 4:
                    raise RuntimeError(f"AUDIT_REASONING_INCOMPLETO:{task_id}:{n}")
                salidas.append({"finding_id": finding_id, "filas": n, "idempotente": True})
                continue
        finally:
            C.cerrar_lector(cn)
        proof = unidad.get("proof") or unidad.get("evidencia")
        if isinstance(proof, str):
            proof = {"archivo": proof}
        if not isinstance(proof, dict) or not proof.get("archivo") or not proof.get("sha256"):
            raise RuntimeError(f"AUDIT_PROOF_AUSENTE:{task_id}")
        pp = Path(proof["archivo"])
        if not pp.is_absolute():
            pp = RAIZ / pp
        try:
            proof_rel = pp.resolve().relative_to(RAIZ).as_posix()
        except ValueError:
            proof_rel = pp.name
        cid = (validacion or {}).get("changeset_id")
        if cid is None:
            m = re.search(r"(\d+)$", task_id)
            cid = int(m.group(1)) if m else None
        cita_cs = f" · #{cid}" if cid is not None else ""
        sid = _aud.abrir_sesion(int(ciclo), "auditor",
                                unidad.get("agente_id") or f"runner@ciclo-{ciclo}",
                                f"ciclo {ciclo} · {task_id}{cita_cs}")
        _aud.registrar_hallazgo(
            sid, finding_id, "test", f"ciclo {ciclo} · {task_id}{cita_cs}",
            str(unidad.get("hipotesis") or unidad.get("id") or "unidad del runner"),
            str(unidad.get("comando") or "tgd_ciclo.py --plan") + cita_cs,
            proof["sha256"], "REPRODUCIDO" if pago == "a" else "REFUTADO",
            antes={"log": proof_rel},
            despues={"task_id": task_id, "pago": pago, "gsh_antes": gsh_antes,
                     "gsh_despues": gsh_despues, "changeset_id": cid},
            veredicto="VERDE" if pago == "a" else "ROJO")
        ref = {"task_id": task_id, "ciclo": int(ciclo),
               "spec": unidad.get("spec"), "proof": proof_rel,
               "sha256": proof["sha256"]}
        filas = [
            ("considerada", f"hipótesis={unidad.get('hipotesis')}; refutador={unidad.get('falsifier')}"),
            ("elegida", f"unidad={task_id}; spec={unidad.get('spec')}"),
            ("evidencia", f"proof={proof_rel}; sha256={proof['sha256']}"),
            ("resultado", f"pago={pago}; gsh={gsh_antes}->{gsh_despues}; "
                          f"validate={(validacion or {}).get('veredicto')}; "
                          f"doble={(validacion or {}).get('doble')}")]
        for paso, (tipo, contenido) in enumerate(filas, 1):
            _aud.registrar_razonamiento(finding_id, paso, tipo, contenido,
                                        json.dumps(ref, ensure_ascii=False, sort_keys=True))
        _aud.cerrar_sesion(sid, "VERDE" if pago == "a" else "ROJO")
        salidas.append({"finding_id": finding_id, "filas": len(filas), "idempotente": False})
    return salidas
