#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Autoriza: PDR-002 (roles y actas), ADR-051 (adversarial), ADR-021 (JEV)
# Cabecera de conexiones: ninguna (acta en memoria; no toca la DB).
"""tgd_roles.py — guardas del acta de roles (C03, PDR-002).

Cinco procedimientos ejecutables, cada uno con su error nombrado:
  · ADVISOR_VOTED: un asesor no emite voto vinculante.
  · AUTHOR_EQUALS_JUDGE: autor y juez del acta son identidades distintas.
  · DISSENT_MISSING: todo disenso (objecion con disenso=True) queda registrado.
  · GATE_BLIND_TO_OBJECTIONS: ninguna objecion queda sin evaluar antes del veredicto.
  · ROLE_SIMULATED: cada rol tiene identidad_hash propio, no vacio y unico.
El modulo es puro (no escribe): valida el acta y devuelve True o aborta.
"""


class RolesError(RuntimeError):
    """Error de acta con codigo estable (el gate lo cita por nombre)."""


def validar_votos(acta):
    """ADVISOR_VOTED: un asesor con voto vinculante invalida el acta."""
    malos = [r.get("rol") for r in acta.get("roles", [])
             if r.get("tipo") == "asesor" and r.get("voto")]
    if malos:
        raise RolesError(f"ADVISOR_VOTED: asesor(es) {malos} con voto vinculante")
    return True


def validar_firmas(acta):
    """AUTHOR_EQUALS_JUDGE: el que construye no firma el veredicto."""
    autor, juez = acta.get("autor"), acta.get("juez")
    if not autor or not juez:
        raise RolesError("AUTHOR_EQUALS_JUDGE: acta sin autor o sin juez")
    if autor == juez:
        raise RolesError(f"AUTHOR_EQUALS_JUDGE: {autor} firma su propio artefacto")
    return True


def validar_disensos(acta):
    """DISSENT_MISSING: toda objecion marcada como disenso esta en disensos."""
    reg = set(acta.get("disensos", []))
    faltan = [o.get("id") for o in acta.get("objeciones", [])
              if o.get("disenso") and o.get("id") not in reg]
    if faltan:
        raise RolesError(f"DISSENT_MISSING: disensos {faltan} no registrados en el acta")
    return True


def validar_objeciones(acta):
    """GATE_BLIND_TO_OBJECTIONS: no hay veredicto con objeciones sin evaluar."""
    pend = [o.get("id") for o in acta.get("objeciones", []) if not o.get("evaluada")]
    if pend:
        raise RolesError(f"GATE_BLIND_TO_OBJECTIONS: objeciones sin evaluar {pend}")
    return True


def validar_identidades(acta):
    """ROLE_SIMULATED: cada rol con identidad_hash propio, no vacio y unico."""
    hs = [r.get("identidad_hash") for r in acta.get("roles", [])]
    if not hs or any(not h for h in hs):
        raise RolesError("ROLE_SIMULATED: rol sin identidad_hash")
    if len(set(hs)) != len(hs):
        raise RolesError("ROLE_SIMULATED: identidad_hash repetido entre roles")
    return True


def validar_acta(acta):
    """Ejecuta las cinco guardas en orden; True si el acta es conforme."""
    validar_identidades(acta)
    validar_votos(acta)
    validar_firmas(acta)
    validar_disensos(acta)
    validar_objeciones(acta)
    return True
