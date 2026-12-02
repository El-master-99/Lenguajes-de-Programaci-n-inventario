import csv
import os
from datetime import date, datetime

import reglas

ESTADOS = ("Operativo", "En reparación", "Prestado", "Por dar de baja", "Dado de baja")

def leer_csv(ruta):
    """Lee un CSV detectando el separador (coma, punto y coma o tabulación) y limpiando espacios.
    Excel en español guarda con ';', por eso no se asume la coma."""
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        muestra = f.readline()
        f.seek(0)
        sep = max((",", ";", "\t"), key=muestra.count)
        lector = csv.DictReader(f, delimiter=sep)
        filas = []
        for fila in lector:
            limpia = {(k or "").strip().lower(): (v or "").strip() for k, v in fila.items()}
            if any(limpia.values()):         
                filas.append(limpia)
        return filas

class Equipo:
    """Clase base de cualquier equipo informático."""
    ETIQUETA = "EQUIPO"          

    def __init__(self, codigo, tipo, marca, modelo, serie, fecha_adquisicion,
                 ubicacion, responsable, estado="Operativo"):
        self.codigo = codigo
        self.tipo = tipo
        self.marca = marca
        self.modelo = modelo
        self.serie = serie
        self.fecha_adquisicion = self._a_fecha(fecha_adquisicion)
        self.ubicacion = ubicacion
        self.responsable = responsable
        self.__estado = None             
        self.estado = estado             
        self.__historial = []            

    @property
    def estado(self):
        return self.__estado

    @estado.setter
    def estado(self, nuevo):
        if nuevo not in ESTADOS:
            raise ValueError(f"Estado no válido: '{nuevo}'. Use: {', '.join(ESTADOS)}")
        self.__estado = nuevo

    @property
    def historial(self):
        return list(self.__historial)   
    @property
    def reparaciones(self):
        return len(self.__historial)

    @staticmethod
    def _a_fecha(valor):
        if isinstance(valor, date):
            return valor
        texto = str(valor).strip()
        for formato in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d"):   
            try:
                return datetime.strptime(texto, formato).date()
            except ValueError:
                pass
        raise ValueError(f"Fecha no válida: '{valor}'. Formato esperado AAAA-MM-DD o DD/MM/AAAA")

    def cambiar_estado(self, nuevo_estado):          
        self.estado = nuevo_estado

    def cambiar_ubicacion(self, ubicacion, responsable=None):   
        self.ubicacion = ubicacion
        if responsable:
            self.responsable = responsable

    def registrar_reparacion(self, descripcion, fecha=None):    
        self.__historial.append((self._a_fecha(fecha or date.today()), descripcion))

    def to_dict(self):
        """Representación como diccionario (la usan los módulos funcional y lógico)."""
        return {"codigo": self.codigo, "tipo": self.tipo, "marca": self.marca,
                "modelo": self.modelo, "serie": self.serie,
                "fecha_adquisicion": self.fecha_adquisicion.isoformat(),
                "ubicacion": self.ubicacion, "responsable": self.responsable,
                "estado": self.estado, "reparaciones": self.reparaciones}

    def mostrar_detalle(self):
        return (f"[{self.codigo}] {self.ETIQUETA} {self.marca} {self.modelo} | "
                f"Estado: {self.estado} | Ubicación: {self.ubicacion} | "
                f"Responsable: {self.responsable}")


class Computadora(Equipo):
    ETIQUETA = "COMPUTADORA"

    def mostrar_detalle(self):                      
        return super().mostrar_detalle() + f" | Serie: {self.serie}"


class Laptop(Equipo):
    ETIQUETA = "LAPTOP"

    def mostrar_detalle(self):
        return super().mostrar_detalle() + f" | Serie: {self.serie} | Reparaciones: {self.reparaciones}"


class Proyector(Equipo):
    ETIQUETA = "PROYECTOR"

    def mostrar_detalle(self):
        return super().mostrar_detalle() + f" | Reparaciones (lámpara/otros): {self.reparaciones}"

class Tablet(Equipo):
    ETIQUETA = "TABLET"

class Impresora(Equipo):
    ETIQUETA = "IMPRESORA"

class Router(Equipo):
    ETIQUETA = "ROUTER"

TIPOS = {"Computadora": Computadora, "Laptop": Laptop, "Proyector": Proyector,
         "Tablet": Tablet, "Impresora": Impresora, "Router": Router}
PREFIJOS = {"Computadora": "PC", "Laptop": "LAP", "Proyector": "PRY",
            "Tablet": "TAB", "Impresora": "IMP", "Router": "ROU"}

def crear_equipo(tipo, **datos):
    """Fábrica: devuelve la subclase adecuada según el tipo (o Equipo genérico)."""
    return TIPOS.get(tipo, Equipo)(tipo=tipo, **datos)

class Inventario:
    CAMPOS_INV = ["codigo", "tipo", "marca", "modelo", "serie", "fecha_adquisicion",
                  "ubicacion", "responsable", "estado", "reparaciones"]

    def __init__(self):
        self.__equipos = {}      
        self.__prestamos = []    

    def __len__(self):
        return len(self.__equipos)

    def registrar(self, equipo):                                  
        if equipo.codigo in self.__equipos:
            print(f"  ⚠ Advertencia: el código {equipo.codigo} ya existe. No se registró.")
            return False
        self.__equipos[equipo.codigo] = equipo
        return True

    def buscar(self, codigo):                                     
        return self.__equipos.get(codigo.strip().upper())

    def todos(self):
        return list(self.__equipos.values())

    def como_dicts(self):
        return [e.to_dict() for e in self.__equipos.values()]

    def generar_codigo(self, tipo):
        pref = PREFIJOS.get(tipo, "EQ")
        usados = [int(c.rsplit("-", 1)[1]) for c in self.__equipos
                  if c.startswith(f"CLA-{pref}-") and c.rsplit("-", 1)[1].isdigit()]
        return f"CLA-{pref}-{(max(usados) + 1 if usados else 1):03d}"

    def actualizar_estado(self, codigo, nuevo_estado):            
        e = self.buscar(codigo)
        if e is None:
            return False, f"No existe el equipo {codigo}."
        if nuevo_estado == "Prestado":
            return False, "Para prestar un equipo use la opción 'Prestar equipo' (registra el préstamo)."
        if e.estado == "Prestado":
            return False, "El equipo está prestado: primero registre su devolución."
        e.cambiar_estado(nuevo_estado)
        return True, f"Estado de {e.codigo} actualizado a '{e.estado}'."

    def actualizar_ubicacion(self, codigo, ubicacion, responsable=None):   # RF05
        e = self.buscar(codigo)
        if e is None:
            return False, f"No existe el equipo {codigo}."
        e.cambiar_ubicacion(ubicacion, responsable)
        return True, f"{e.codigo} ahora está en '{e.ubicacion}' (responsable: {e.responsable})."

    def registrar_reparacion(self, codigo, descripcion, fecha=None):       # RF06
        e = self.buscar(codigo)
        if e is None:
            return False, f"No existe el equipo {codigo}."
        e.registrar_reparacion(descripcion, fecha)
        return True, f"Reparación registrada en {e.codigo}. Total: {e.reparaciones}."

    def prestar(self, codigo, prestado_a, fecha=None):
        e = self.buscar(codigo)
        if e is None:
            return False, f"No existe el equipo {codigo}."
        hecho = reglas.hecho_de(e.to_dict())
        if not reglas.puede_prestarse(hecho):
            return False, "Préstamo rechazado: " + reglas.motivo_rechazo_prestamo(hecho) + "."
        e.cambiar_estado("Prestado")
        self.__prestamos.append({"codigo": e.codigo, "prestado_a": prestado_a,
                                 "fecha_prestamo": (fecha or date.today()).isoformat(),
                                 "fecha_devolucion": ""})
        return True, f"Préstamo autorizado: {e.codigo} entregado a {prestado_a}."

    def devolver(self, codigo, fecha=None):
        e = self.buscar(codigo)
        if e is None:
            return False, f"No existe el equipo {codigo}."
        for p in self.__prestamos:
            if p["codigo"] == e.codigo and not p["fecha_devolucion"]:
                p["fecha_devolucion"] = (fecha or date.today()).isoformat()
                e.cambiar_estado("Operativo")
                return True, f"Devolución registrada: {e.codigo} vuelve a 'Operativo'."
        return False, f"El equipo {e.codigo} no tiene un préstamo vigente."

    def prestamos_vigentes(self):
        return [dict(p) for p in self.__prestamos if not p["fecha_devolucion"]]

    def cargar_csv(self, ruta_inv, ruta_rep=None, ruta_pre=None):
        self.__equipos.clear()
        self.__prestamos.clear()
        filas = leer_csv(ruta_inv)
        obligatorias = {"codigo", "tipo", "marca", "modelo", "serie", "fecha_adquisicion",
                        "ubicacion", "responsable", "estado"}
        if filas and not obligatorias <= set(filas[0]):
            faltan = ", ".join(sorted(obligatorias - set(filas[0])))
            raise ValueError(f"Al archivo {os.path.basename(ruta_inv)} le faltan columnas: {faltan}")
        for n, fila in enumerate(filas, start=2):           # n = número de fila en la hoja
            try:
                self.registrar(crear_equipo(
                    fila["tipo"], codigo=fila["codigo"].upper(), marca=fila["marca"], modelo=fila["modelo"],
                    serie=fila["serie"], fecha_adquisicion=fila["fecha_adquisicion"],
                    ubicacion=fila["ubicacion"], responsable=fila["responsable"], estado=fila["estado"]))
            except ValueError as err:
                raise ValueError(f"{os.path.basename(ruta_inv)}, fila {n}: {err}")
        if ruta_rep and os.path.exists(ruta_rep):
            for fila in leer_csv(ruta_rep):
                e = self.buscar(fila["codigo"])
                if e:
                    e.registrar_reparacion(fila["descripcion"], fila["fecha"])
        if ruta_pre and os.path.exists(ruta_pre):
            self.__prestamos.extend(leer_csv(ruta_pre))

    def guardar_csv(self, ruta_inv, ruta_rep, ruta_pre):
        with open(ruta_inv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=self.CAMPOS_INV)
            w.writeheader()
            w.writerows(self.como_dicts())
        with open(ruta_rep, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(["codigo", "fecha", "descripcion"])
            for e in self.__equipos.values():
                for fecha, desc in e.historial:
                    w.writerow([e.codigo, fecha.isoformat(), desc])
        with open(ruta_pre, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["codigo", "prestado_a", "fecha_prestamo", "fecha_devolucion"])
            w.writeheader()
            w.writerows(self.__prestamos)
