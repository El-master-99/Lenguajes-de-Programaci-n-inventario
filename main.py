import os
import sys
from datetime import date

import equipos
import reglas
import reportes
import calculos

BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_INV = os.path.join(BASE, "datos", "inventario.csv")
RUTA_REP = os.path.join(BASE, "datos", "reparaciones.csv")
RUTA_PRE = os.path.join(BASE, "datos", "prestamos.csv")

def pedir(texto, obligatorio=True):
    while True:
        v = input(texto).strip()
        if v or not obligatorio:
            return v
        print("  Este dato es obligatorio.")

def pedir_fecha(texto):
    while True:
        v = pedir(texto + " (AAAA-MM-DD): ")
        try:
            return date.fromisoformat(v)
        except ValueError:
            print("  Fecha no válida.")

def elegir_estado():
    for i, e in enumerate(equipos.ESTADOS, 1):
        print(f"   {i}. {e}")
    while True:
        v = pedir("  Elija el estado (número): ")
        if v.isdigit() and 1 <= int(v) <= len(equipos.ESTADOS):
            return equipos.ESTADOS[int(v) - 1]
        print("  Opción no válida.")

def elegir_tipo():
    tipos = list(equipos.TIPOS)
    for i, t in enumerate(tipos, 1):
        print(f"   {i}. {t}")
    while True:
        v = pedir("  Elija el tipo (número): ")
        if v.isdigit() and 1 <= int(v) <= len(tipos):
            return tipos[int(v) - 1]
        print("  Opción no válida.")

def tabla(df):
    print(df.to_string(index=False) if len(df) else "  (sin resultados)")

def registrar(inv):
    print("\n-- Registrar equipo --")
    tipo = elegir_tipo()
    codigo = inv.generar_codigo(tipo)
    print(f"  Código asignado: {codigo}")
    try:
        e = equipos.crear_equipo(
            tipo, codigo=codigo, marca=pedir("  Marca: "), modelo=pedir("  Modelo: "),
            serie=pedir("  Serie: "), fecha_adquisicion=pedir_fecha("  Fecha de adquisición"),
            ubicacion=pedir("  Ubicación: "), responsable=pedir("  Responsable: "))
    except ValueError as err:
        print("  X", err); return
    if inv.registrar(e):
        print("  Equipo registrado.")

def buscar(inv):
    e = inv.buscar(pedir("\nCódigo del equipo: "))
    if not e:
        print("  No existe un equipo con ese código."); return
    print("  " + e.mostrar_detalle())
    h = reglas.hecho_de(e.to_dict())
    print(f"  Antigüedad: {h['antiguedad']} años | Condición: {reglas.condicion(h)}")
    for fecha, desc in e.historial:
        print(f"    · {fecha}  {desc}")

def evaluar(inv):
    e = inv.buscar(pedir("\nCódigo del equipo a evaluar: "))
    if not e:
        print("  No existe un equipo con ese código."); return
    h = reglas.hecho_de(e.to_dict())
    print(f"  Conclusiones deducidas: {sorted(reglas.inferir(h)) or '(ninguna)'}")
    print(f"  Condición: {reglas.condicion(h)}")
    if reglas.es_candidato_baja(h):
        print("  Motivos: " + "; ".join(reglas.motivos_baja(h)))

def cambiar_estado(inv):
    cod = pedir("\nCódigo del equipo: ")
    if not inv.buscar(cod):
        print("  No existe un equipo con ese código."); return
    print(inv.actualizar_estado(cod, elegir_estado())[1])

def cambiar_ubicacion(inv):
    cod = pedir("\nCódigo del equipo: ")
    if not inv.buscar(cod):
        print("  No existe un equipo con ese código."); return
    print(inv.actualizar_ubicacion(cod, pedir("  Nueva ubicación: "),
                                   pedir("  Nuevo responsable (Enter = mismo): ", False) or None)[1])

def reparacion(inv):
    cod = pedir("\nCódigo del equipo: ")
    if not inv.buscar(cod):
        print("  No existe un equipo con ese código."); return
    print(inv.registrar_reparacion(cod, pedir("  Descripción de la reparación: "),
                                   pedir_fecha("  Fecha"))[1])

def prestar(inv):
    print(inv.prestar(pedir("\nCódigo del equipo: "), pedir("  Prestado a: "))[1])

def devolver(inv):
    print(inv.devolver(pedir("\nCódigo del equipo: "))[1])

def df_actual(inv):
    return reportes.a_dataframe(inv.como_dicts())

def ver_candidatos(inv):
    print("\n-- Equipos candidatos a baja --")
    tabla(reportes.candidatos_baja(df_actual(inv)))

def listar_ubicacion(inv):
    df = df_actual(inv)
    ubic = sorted(df["ubicacion"].unique())
    for i, u in enumerate(ubic, 1):
        print(f"   {i}. {u}")
    v = pedir("  Elija la ubicación (número): ")
    if v.isdigit() and 1 <= int(v) <= len(ubic):
        tabla(reportes.equipos_de(df, ubic[int(v) - 1]))
    else:
        print("  Opción no válida.")

def reportes_generales(inv):
    df = df_actual(inv)
    print("\n=== RESUMEN GENERAL ===")
    for k, v in reportes.resumen_general(df).items():
        print(f"  {k}: {v}")
    print("\n=== EQUIPOS POR ESTADO ===");     tabla(reportes.por_estado(df))
    print("\n=== EQUIPOS POR TIPO ===");       tabla(reportes.por_tipo(df))
    print("\n=== EQUIPOS POR CONDICIÓN (según reglas) ===");  tabla(reportes.por_condicion(df))
    print("\n=== EQUIPOS POR UBICACIÓN Y ESTADO ===");        print(reportes.por_ubicacion(df).to_string())
    if pedir("\n¿Exportar el reporte completo a CSV? (s/n): ").lower() == "s":
        ruta = os.path.join(BASE, "datos", "reporte_inventario.csv")
        reportes.exportar(df, ruta)
        print(f"  Reporte guardado en {ruta}")


def guardar(inv):
    inv.guardar_csv(RUTA_INV, RUTA_REP, RUTA_PRE)
    print("  Datos guardados en la carpeta 'datos'.")

MENU = [
    ("Registrar equipo", registrar), ("Buscar equipo por código", buscar),
    ("Evaluar equipo con las reglas", evaluar), ("Cambiar estado", cambiar_estado),
    ("Cambiar ubicación / responsable", cambiar_ubicacion), ("Registrar reparación", reparacion),
    ("Prestar equipo", prestar), ("Devolver equipo", devolver),
    ("Ver candidatos a baja", ver_candidatos), ("Listar equipos de una ubicación", listar_ubicacion),
    ("Reportes del inventario", reportes_generales), ("Guardar datos", guardar),
]

def menu(inv):
    while True:
        print("\n" + "=" * 52)
        print(" INVENTARIO DE EQUIPOS INFORMÁTICOS – COLEGIO CLARETIANO")
        print("=" * 52)
        for i, (texto, _) in enumerate(MENU, 1):
            print(f" {i:>2}. {texto}")
        print("  0. Salir")
        op = input("Opción: ").strip()
        if op == "0":
            if input("¿Guardar los cambios antes de salir? (s/n): ").strip().lower() == "s":
                guardar(inv)
            print("Hasta luego."); return
        if op.isdigit() and 1 <= int(op) <= len(MENU):
            MENU[int(op) - 1][1](inv)
        else:
            print("  Opción no válida.")

def main():
    inv = equipos.Inventario()
    try:
        inv.cargar_csv(RUTA_INV, RUTA_REP, RUTA_PRE)
    except FileNotFoundError as err:
        print("No se encontró el archivo de datos:", err); sys.exit(1)
    except ValueError as err:
        print("Error en los datos:", err); sys.exit(1)
    else:
        menu(inv)


if __name__ == "__main__":
    main()
