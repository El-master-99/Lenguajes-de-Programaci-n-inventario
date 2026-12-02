SISTEMA DE SEGUIMIENTO DEL INVENTARIO DE EQUIPOS INFORMÁTICOS – COLEGIO CLARETIANO DE HUANCAYO

Requisitos: Python 3.9 o superior y Pandas  (pip install pandas)

Ejecución (desde esta carpeta):
    python main.py          menú interactivo
    python main.py --demo   prueba automática de todas las funciones (no modifica los CSV)

Archivos:
    equipos.py    POO: clases Equipo (y subclases) e Inventario; carga/guardado de CSV   (multiparadigma)
    reglas.py     Hechos, reglas y motor de inferencia                                   (lógico)
    calculos.py   Funciones puras: map, filter, reduce, lambda, composición, generador    (funcional)
    reportes.py   Reportes con Pandas (groupby, crosstab)                                (multiparadigma)
    main.py       Menú de consola y demo
    datos/        inventario.csv, reparaciones.csv, prestamos.csv (datos de ejemplo)

Los umbrales de baja (UMBRAL_ANTIGUEDAD y UMBRAL_REPARACIONES) están al inicio de reglas.py.
