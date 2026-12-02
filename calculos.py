from datetime import date
from functools import reduce

def antiguedad_anios(fecha_iso, hoy):
    """Años completos transcurridos desde la fecha de adquisición (AAAA-MM-DD)."""
    return (hoy - date.fromisoformat(fecha_iso)).days // 365

def con_antiguedad(equipos, hoy):
    """Devuelve una NUEVA lista de diccionarios con la clave 'antiguedad' añadida."""
    return list(map(lambda e: {**e, "antiguedad": antiguedad_anios(e["fecha_adquisicion"], hoy)}, equipos))

def filtrar(equipos, **criterios):
    """Equipos que cumplen todos los criterios campo=valor."""
    return list(filter(lambda e: all(e[k] == v for k, v in criterios.items()), equipos))

def por_estado(equipos, estado):
    return filtrar(equipos, estado=estado)

def equipos_en(ubicacion, equipos):
    """GENERADOR: entrega uno a uno los equipos de una ubicación (yield)."""
    for e in equipos:
        if e["ubicacion"] == ubicacion:
            yield e

def contar_por(campo, equipos):
    """Cuenta equipos por el valor de un campo usando reduce (sin mutar nada)."""
    return reduce(lambda acc, e: {**acc, e[campo]: acc.get(e[campo], 0) + 1}, equipos, {})

def porcentaje(parte, total):
    return 0.0 if total == 0 else round(100 * parte / total, 1)

def pct_operativos(equipos):
    return porcentaje(len(por_estado(equipos, "Operativo")), len(equipos))

def total_reparaciones(equipos):
    return sum(map(lambda e: e["reparaciones"], equipos))

def antiguedad_promedio(equipos_con_antig):
    """Promedio de la clave 'antiguedad' (requiere haber aplicado con_antiguedad)."""
    if not equipos_con_antig:
        return 0.0
    return round(sum(map(lambda e: e["antiguedad"], equipos_con_antig)) / len(equipos_con_antig), 1)

def componer(*funciones):
    """componer(f, g, h)(x) == h(g(f(x))): construye una tubería de transformaciones."""
    return lambda x: reduce(lambda acc, f: f(acc), funciones, x)
