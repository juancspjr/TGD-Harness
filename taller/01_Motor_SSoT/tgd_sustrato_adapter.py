#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Adaptador de E/S declarado: el nucleo importa este contrato, no la tecnologia.
# Sustituible por otro proveedor sin cambiar una linea del nucleo.
# Cabecera de conexiones: filesystem -> ruta del contrato (lectura); sqlite3 -> ninguno; runtime -> ninguno; red -> ninguna.\n# Autoriza: ADR-011, ADR-053, PDR-008.
from pathlib import Path


def leer_texto(ruta):
    """Contrato de lectura de texto. Proveedor por defecto: filesystem."""
    return Path(ruta).read_text(encoding="utf-8")
