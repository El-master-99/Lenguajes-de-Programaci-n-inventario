SISTEMA DE SEGUIMIENTO DEL INVENTARIO DE EQUIPOS INFORMÁTICOS – COLEGIO CLARETIANO DE HUANCAYO

Requisitos: Python 3.9 o superior y Pandas  (pip install pandas)

Ejecución (desde esta carpeta):
    python main.py          menú interactivo
    python main.py --demo   prueba automática de todas las funciones (no modifica los CSV)

Archivos:<br>
    equipos.py    POO: clases Equipo (y subclases) e Inventario; carga/guardado de CSV   (multiparadigma)<br>
    reglas.py     Hechos, reglas y motor de inferencia                                   (lógico)<br>
    calculos.py   Funciones puras: map, filter, reduce, lambda, composición, generador    (funcional)<br>
    reportes.py   Reportes con Pandas (groupby, crosstab)                                (multiparadigma)<br>
    main.py       Menú de consola<br>
    datos/        inventario.csv, reparaciones.csv, prestamos.csv (datos de ejemplo)
