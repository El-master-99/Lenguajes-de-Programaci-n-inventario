import operator
from datetime import date

import calculos

UMBRAL_ANTIGUEDAD = 6       
UMBRAL_REPARACIONES = 3    

_OPS = {"==": operator.eq, "!=": operator.ne, ">=": operator.ge,
        ">": operator.gt, "<=": operator.le, "<": operator.lt}

REGLAS = [
    ("fuera_de_servicio", [("estado", "==", "Dado de baja")]),
    ("prestado",          [("estado", "==", "Prestado")]),

    ("candidato_baja", [("antiguedad", ">=", UMBRAL_ANTIGUEDAD), ("no", "fuera_de_servicio")]),
    ("candidato_baja", [("reparaciones", ">=", UMBRAL_REPARACIONES), ("no", "fuera_de_servicio")]),
    ("candidato_baja", [("estado", "==", "Por dar de baja")]),

    ("requiere_mantenimiento", [("estado", "==", "En reparación")]),
    ("requiere_mantenimiento", [("estado", "==", "Operativo"), ("reparaciones", ">=", 1),
                                ("no", "candidato_baja")]),

    ("puede_prestarse", [("estado", "==", "Operativo"), ("no", "prestado"),
                         ("no", "candidato_baja")]),
]

def conclusiones_posibles():
    return sorted({c for c, _ in REGLAS})

def _cumple(condicion, hecho):
    if condicion[0] == "no":                      
        return not probar(condicion[1], hecho)
    campo, op, valor = condicion
    return _OPS[op](hecho[campo], valor)

def probar(conclusion, hecho):
    """Consulta: ¿se puede demostrar 'conclusion' para este hecho?"""
    return any(all(_cumple(c, hecho) for c in condiciones)
               for concl, condiciones in REGLAS if concl == conclusion)

def inferir(hecho):
    """Todas las conclusiones que se pueden deducir del hecho."""
    return {c for c in conclusiones_posibles() if probar(c, hecho)}

def hecho_de(equipo_dict, hoy=None):
    """Convierte el diccionario de un equipo en un hecho (añade la antigüedad)."""
    hoy = hoy or date.today()
    return {**equipo_dict,
            "antiguedad": calculos.antiguedad_anios(equipo_dict["fecha_adquisicion"], hoy)}

def es_candidato_baja(hecho):
    return probar("candidato_baja", hecho)

def puede_prestarse(hecho):
    return probar("puede_prestarse", hecho)

def condicion(hecho):
    """Etiqueta única para reportes, según prioridad de las conclusiones."""
    c = inferir(hecho)
    if "fuera_de_servicio" in c:
        return "Fuera de servicio"
    if "candidato_baja" in c:
        return "Candidato a baja"
    if "prestado" in c:
        return "Prestado"
    if "requiere_mantenimiento" in c:
        return "Requiere mantenimiento"
    return "Operativo"

def motivos_baja(hecho):
    """Explica por qué un equipo es candidato a baja (para mostrar al usuario)."""
    m = []
    if hecho["antiguedad"] >= UMBRAL_ANTIGUEDAD:
        m.append(f"antigüedad de {hecho['antiguedad']} años (límite {UMBRAL_ANTIGUEDAD})")
    if hecho["reparaciones"] >= UMBRAL_REPARACIONES:
        m.append(f"{hecho['reparaciones']} reparaciones (límite {UMBRAL_REPARACIONES})")
    if hecho["estado"] == "Por dar de baja":
        m.append("marcado manualmente 'Por dar de baja'")
    return m

def motivo_rechazo_prestamo(hecho):
    if probar("fuera_de_servicio", hecho):
        return "el equipo está dado de baja"
    if probar("prestado", hecho):
        return "el equipo ya está prestado"
    if es_candidato_baja(hecho):
        return "el equipo es candidato a baja: " + "; ".join(motivos_baja(hecho))
    return f"el equipo no está operativo (estado: {hecho['estado']})"
