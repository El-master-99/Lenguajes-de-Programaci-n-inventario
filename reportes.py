from datetime import date

import pandas as pd

import calculos
import reglas

COLUMNAS_LISTADO = ["codigo", "tipo", "marca", "modelo", "ubicacion", "estado",
                    "antiguedad", "reparaciones", "condicion"]

def a_dataframe(equipos_dict, hoy=None):
    hoy = hoy or date.today()
    df = pd.DataFrame(calculos.con_antiguedad(equipos_dict, hoy))
    df["condicion"] = [reglas.condicion(reglas.hecho_de(e, hoy)) for e in equipos_dict]
    return df

def resumen_general(df):
    eq = df.to_dict("records")
    return {"Total de equipos": len(df),
            "% de equipos operativos": calculos.pct_operativos(eq),
            "Candidatos a baja": int((df["condicion"] == "Candidato a baja").sum()),
            "Antigüedad promedio (años)": calculos.antiguedad_promedio(eq),
            "Reparaciones registradas": calculos.total_reparaciones(eq)}

def por_estado(df):
    return df.groupby("estado").size().rename("cantidad").reset_index()

def por_tipo(df):
    return df.groupby("tipo").size().rename("cantidad").reset_index()

def por_condicion(df):
    return df.groupby("condicion").size().rename("cantidad").reset_index()

def por_ubicacion(df):
    return pd.crosstab(df["ubicacion"], df["estado"], margins=True, margins_name="Total")

def candidatos_baja(df):
    return df.loc[df["condicion"] == "Candidato a baja", COLUMNAS_LISTADO] \
             .sort_values("antiguedad", ascending=False).reset_index(drop=True)

def equipos_de(df, ubicacion):
    return df.loc[df["ubicacion"] == ubicacion, COLUMNAS_LISTADO].reset_index(drop=True)

def exportar(df, ruta):
    df.to_csv(ruta, index=False, encoding="utf-8-sig")
