"""
figuras.py - Dibuja todas las figuras del informe.

Aquí no se resuelve nada: cada función lee las tablas que el notebook ha guardado en
`resultados/` (y los datos de `datos/`), dibuja una figura con Matplotlib, la guarda en
`figuras/` y devuelve la ruta del archivo.

    import figuras
    figuras.dibujar_todas()

No hace falta leer este archivo para entender el modelo: es solo dibujo.
"""
import logging
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle
from matplotlib.patheffects import withStroke

CARPETA = Path(__file__).resolve().parent
DATOS, RESULTADOS, FIGURAS = CARPETA / "datos", CARPETA / "resultados", CARPETA / "figuras"
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # si no está la fuente Inter, usa otra

# ---------------------------------------------------------------------------- estilo
AZUL, MARINO, NARANJA, VERDE_AGUA = "#2a78d6", "#104281", "#eb6834", "#1baf7a"
ROJO, VERDE = "#d03b3b", "#2f9e5b"
TINTA, TINTA2, GRIS, REJILLA, TIERRA = "#0b0b0b", "#52514e", "#b9b8ae", "#e6e5e0", "#efeeea"
AZUL_CLARO, NARANJA_CLARO, VERDE_CLARO, GRIS_CLARO = "#e7f1fb", "#fbebe3", "#e3f5ee", "#f4f3f0"

plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 9.5, "text.color": TINTA,
    "axes.edgecolor": GRIS, "axes.labelcolor": TINTA2, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": TINTA2, "ytick.color": TINTA2, "xtick.labelsize": 8.5, "ytick.labelsize": 8.5,
    "grid.color": REJILLA, "grid.linewidth": 0.8, "figure.facecolor": "white", "savefig.facecolor": "white",
})

# nombres cortos de los estadios para los gráficos y los mapas
NOMBRE = {"BER": "Bernabéu (Madrid)", "MET": "Metropolitano (Madrid)", "CAM": "Camp Nou (Barcelona)",
          "RCD": "RCDE Stadium (Barcelona)", "CAR": "La Cartuja (Sevilla)", "SMA": "San Mamés (Bilbao)",
          "ANO": "Anoeta (San Sebastián)", "ROM": "Nueva Romareda (Zaragoza)", "GCA": "Gran Canaria (Las Palmas)",
          "RIA": "Riazor (A Coruña)", "ROS": "La Rosaleda (Málaga)", "MES": "Nou Mestalla (Valencia)",
          "BAL": "Balaídos (Vigo)", "LUZ": "Luz (Lisboa)", "ALV": "Alvalade (Lisboa)", "DRA": "Dragão (Oporto)",
          "HAS": "Hassan II (Casablanca)", "RAB": "Moulay Abdellah (Rabat)", "TAN": "Tánger", "MRK": "Marrakech",
          "AGA": "Agadir", "FES": "Fez"}
EN_EL_MAPA = {"BER": "Bernabéu", "MET": "Metropolitano", "CAM": "Camp Nou", "RCD": "RCDE", "CAR": "Sevilla",
              "SMA": "Bilbao", "ANO": "San Sebastián", "ROM": "Zaragoza", "GCA": "Las Palmas", "LUZ": "Luz",
              "ALV": "Alvalade", "DRA": "Oporto", "HAS": "Hassan II", "RAB": "Rabat", "TAN": "Tánger",
              "MRK": "Marrakech", "AGA": "Agadir", "FES": "Fez", "MES": "Valencia", "BAL": "Vigo",
              "RIA": "A Coruña", "ROS": "Málaga"}
# los estadios de una misma ciudad se dibujan un poco separados (en grados); posición de cada rótulo (en puntos)
SEPARAR = {"BER": (-0.25, 0.0), "MET": (0.25, 0.0), "CAM": (0.2, 0.08), "RCD": (-0.2, -0.08),
           "LUZ": (-0.2, -0.06), "ALV": (0.2, 0.06)}
ROTULO = {"BER": (-8, 7, "right"), "MET": (8, -13, "left"), "CAM": (9, 5, "left"), "RCD": (8, -13, "left"),
          "CAR": (-9, -3, "right"), "SMA": (-8, 7, "right"), "ANO": (8, 7, "left"), "GCA": (0, -15, "center"),
          "LUZ": (-9, -11, "right"), "ALV": (-9, 6, "right"), "DRA": (-9, -3, "right"), "HAS": (-9, -11, "right"),
          "RAB": (-9, 6, "right"), "AGA": (-9, -3, "right"), "BAL": (-9, -3, "right"), "RIA": (-8, 7, "right"),
          "ROS": (8, -11, "left"), "MES": (9, -3, "left")}
PAIS = {"ES": "España", "PT": "Portugal", "MA": "Marruecos"}
CLASE = {"ESP": "anfitrion", "POR": "anfitrion", "MAR": "anfitrion", "CEN": "centenario", "NOR": "normal"}
COLOR_CLASE = {"anfitrion": AZUL, "centenario": NARANJA, "normal": TINTA2}
NOMBRE_CLASE = {"anfitrion": "Grupo de un país anfitrión", "centenario": "Grupo del centenario (3 viajes)",
                "normal": "Grupo normal"}


# ---------------------------------------------------------------------------- ayudas
def _leer(nombre):
    return pd.read_csv(RESULTADOS / nombre)


def _estadios():
    return pd.read_csv(DATOS / "estadios.csv", index_col="id")


def _contorno():
    return pd.read_csv(DATOS / "contorno_mapa.csv")


def _km(valor):
    """12345.6 -> '12.346' (miles con punto, como se escribe en español)."""
    return f"{int(valor + 0.5):,}".replace(",", ".")


def _dec(valor, decimales=2):
    """4.6598 -> '4,66' (decimales con coma)."""
    return f"{valor:.{decimales}f}".replace(".", ",")


def _con_signo(valor):
    return ("+" if valor > 0 else "−") + _km(abs(valor))


def _distancia(est, a, b):
    """Distancia en línea recta [km] entre dos estadios (fórmula de haversine)."""
    f1, f2 = math.radians(est.lat[a]), math.radians(est.lat[b])
    h = (math.sin((f2 - f1) / 2) ** 2
         + math.cos(f1) * math.cos(f2) * math.sin(math.radians(est.lon[b] - est.lon[a]) / 2) ** 2)
    return 2 * 6371.0088 * math.asin(math.sqrt(h))


def _titulos(fig, titulo, subtitulo=None, x=0.012, letra=12):
    """Un título que dice lo que se ve en la figura y, debajo, una línea más discreta."""
    alto = fig.get_figheight()
    fig.text(x, 1 - 0.10 / alto, titulo, fontsize=letra, fontweight="semibold", va="top", linespacing=1.25)
    if subtitulo:
        lineas = titulo.count("\n") + 1
        fig.text(x, 1 - (0.16 + 0.215 * lineas * letra / 12) / alto, subtitulo, fontsize=letra - 3, color=TINTA2,
                 va="top", linespacing=1.3)


def _guardar(fig, nombre, recortar=True):
    FIGURAS.mkdir(exist_ok=True)
    ruta = FIGURAS / nombre
    if recortar:
        fig.savefig(ruta, dpi=200, bbox_inches="tight", pad_inches=0.12)
    else:
        fig.savefig(ruta, dpi=200)          # tamaño exacto, para las figuras que van en pareja
    plt.close(fig)
    return str(ruta)


def _lienzo(ancho, alto):
    """Una figura en blanco cuyas coordenadas son pulgadas, para los esquemas dibujados a mano."""
    fig = plt.figure(figsize=(ancho, alto))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, ancho)
    ax.set_ylim(0, alto)
    ax.axis("off")
    return fig, ax


def _caja(ax, x, y, ancho, alto, color, radio=0.08):
    ax.add_patch(FancyBboxPatch((x, y), ancho, alto, boxstyle=f"round,pad=0,rounding_size={radio}",
                                facecolor=color, edgecolor="none", linewidth=0, zorder=1))


def _miles(ax, eje="x"):
    formato = matplotlib.ticker.FuncFormatter(lambda v, _pos: f"{v:,.0f}".replace(",", ".").replace("-", "−"))
    (ax.xaxis if eje == "x" else ax.yaxis).set_major_formatter(formato)


# ------------------------------------------------------------------------------ mapas
def _mapa_base(ax, contorno):
    for (_pais, _parte), trozo in contorno.groupby(["pais", "parte"]):
        ax.fill(trozo.lon, trozo.lat, facecolor=TIERRA, edgecolor="#cfcdc4", linewidth=0.7, zorder=1)
    ax.set_xlim(-17.5, 4.5)
    ax.set_ylim(27.0, 44.6)
    ax.set_aspect(1.25)
    ax.axis("off")


def _donde(est, s):
    dx, dy = SEPARAR.get(s, (0.0, 0.0))
    return est.lon[s] + dx, est.lat[s] + dy


def _dibujar_plan(ax, plan, est, contorno, rotulos=True, letra=8.5):
    """Una línea por grupo entre los dos estadios de su hub; el punto es más grande si acoge dos grupos."""
    _mapa_base(ax, contorno)
    veces, grupos_en = {}, {}
    for g in plan.itertuples():
        a, b = g.estadio_1, g.estadio_2
        n = veces.get((a, b), 0)                    # dos grupos en la misma pareja: la segunda línea va curvada
        veces[(a, b)] = n + 1
        for s in (a, b):
            grupos_en[s] = grupos_en.get(s, 0) + 1
        ax.annotate("", xy=_donde(est, b), xytext=_donde(est, a), zorder=3,
                    arrowprops=dict(arrowstyle="-", color=COLOR_CLASE[CLASE[g.tipo]], linewidth=2.3,
                                    connectionstyle=f"arc3,rad={0.25 * n}", shrinkA=0, shrinkB=0))
    for s, n_grupos in grupos_en.items():
        ax.scatter(*_donde(est, s), s=95 if n_grupos == 2 else 38, zorder=4, facecolor=TINTA, edgecolor="white",
                   linewidth=1.2)
        if rotulos:
            dx, dy, lado = ROTULO.get(s, (8, 4, "left"))
            ax.annotate(EN_EL_MAPA[s], _donde(est, s), xytext=(dx, dy), textcoords="offset points",
                        fontsize=letra, ha=lado, zorder=5)


def _leyenda_plan(ax, letra=8.5, **donde):
    for clase in ("anfitrion", "centenario", "normal"):
        ax.plot([], [], color=COLOR_CLASE[clase], linewidth=2.3, label=NOMBRE_CLASE[clase])
    ax.scatter([], [], s=38, color=TINTA, label="Estadio con 1 grupo")
    ax.scatter([], [], s=95, color=TINTA, label="Estadio con 2 grupos")
    ax.legend(frameon=False, fontsize=letra, labelspacing=0.5, **donde)


def mapa_del_plan(plan="plan_equilibrado.csv", nombre="mapa_plan.png", con_titulo=True):
    """Mapa del plan equilibrado: una línea por grupo entre los dos estadios de su hub."""
    plan, est = _leer(plan), _estadios()
    fig = plt.figure(figsize=(5.6, 5.45 if con_titulo else 4.85))
    ax = fig.add_axes([0.0, 0.0, 1.0, 0.89 if con_titulo else 1.0])
    _dibujar_plan(ax, plan, est, _contorno(), letra=8)
    _leyenda_plan(ax, loc="lower right", letra=7.6)
    if con_titulo:
        _titulos(fig, f"Plan equilibrado: ningún grupo juega en estadios a más de {_km(plan.distancia_km.max())} km",
                 "Una línea por grupo, que une los dos estadios de su hub. Los estadios de una misma ciudad\n"
                 "se dibujan un poco separados.", letra=10.5)
    return _guardar(fig, nombre)


def mapas_regla_ciudades():
    """El plan de viaje mínimo con la regla de un partido por ciudad y día y sin ella, uno al lado del otro."""
    con_regla, sin_regla = _leer("plan_viaje_minimo.csv"), _leer("plan_sin_regla_ciudades.csv")
    est, contorno = _estadios(), _contorno()
    fig = plt.figure(figsize=(7.2, 4.75))
    km = [con_regla.viaje_km.sum(), sin_regla.viaje_km.sum()]
    cabeceras = [f"Con la regla: {_km(km[0])} km", f"Sin la regla: {_km(km[1])} km"]
    for i, plan in enumerate((con_regla, sin_regla)):
        ax = fig.add_axes([0.005 + 0.5 * i, 0.085, 0.49, 0.68])
        _dibujar_plan(ax, plan, est, contorno, rotulos=False)
        ax.text(-17.0, 45.3, cabeceras[i], fontsize=10.5, fontweight="semibold", va="bottom", clip_on=False)
        for s in ("BER", "CAM", "LUZ"):                    # las tres ciudades con dos estadios
            ax.annotate({"BER": "Madrid", "CAM": "Barcelona", "LUZ": "Lisboa"}[s], (est.lon[s], est.lat[s]),
                        xytext={"BER": (0, 11), "CAM": (-4, 11), "LUZ": (-12, -4)}[s], textcoords="offset points",
                        fontsize=8, color=TINTA2, ha={"BER": "center", "CAM": "center", "LUZ": "right"}[s])
    # leyenda común a los dos mapas
    ax = fig.add_axes([0, 0, 1, 0.085])
    ax.axis("off")
    for clase in ("anfitrion", "centenario", "normal"):
        ax.plot([], [], color=COLOR_CLASE[clase], linewidth=2.3, label=NOMBRE_CLASE[clase])
    ax.scatter([], [], s=38, color=TINTA, label="Estadio con 1 grupo")
    ax.scatter([], [], s=95, color=TINTA, label="Estadio con 2 grupos")
    ax.legend(loc="center", ncol=5, frameon=False, fontsize=8, handlelength=1.4, columnspacing=1.3,
              handletextpad=0.5)
    _titulos(fig, f"Sin la regla de las ciudades, el viaje baja un {100 * (1 - km[1] / km[0]):.0f} %",
             "Plan de viaje mínimo en los dos casos. Cada línea es un grupo. Sin la regla, Madrid, Barcelona y "
             "Lisboa acogen grupos\nenteros en sus dos estadios, que están a menos de 8 km, y esas líneas casi "
             "desaparecen del mapa.")
    return _guardar(fig, "mapa_regla_ciudades.png")


def mapa_de_estadios():
    """Dónde están los 22 estadios y cómo de lejos quedan los extremos. Figura de media página de ancho."""
    est = _estadios()
    fig = plt.figure(figsize=(3.6, 4.1))
    ax = fig.add_axes([0.03, 0.02, 0.94, 0.82])
    _mapa_base(ax, _contorno())
    for a, b, a_que_altura in (("SMA", "AGA", 0.36), ("GCA", "CAR", 0.42)):
        ax.plot([est.lon[a], est.lon[b]], [est.lat[a], est.lat[b]], color=NARANJA, linewidth=1.1,
                linestyle=(0, (4, 3)), zorder=2)
        x = est.lon[a] + a_que_altura * (est.lon[b] - est.lon[a])
        y = est.lat[a] + a_que_altura * (est.lat[b] - est.lat[a])
        ax.text(x, y, f"{_km(_distancia(est, a, b))} km", fontsize=7.2, fontweight="semibold", ha="center",
                va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor=NARANJA, linewidth=0.8))
    estilo = {"confirmado": dict(facecolor=MARINO, edgecolor="white", s=26, linewidth=0.8),
              "candidato": dict(facecolor="white", edgecolor=NARANJA, s=24, linewidth=1.4),
              "retirado": dict(facecolor=GRIS, edgecolor="white", s=18, linewidth=0.7)}
    for s in est.index:
        ax.scatter(*_donde(est, s), zorder=4, **estilo[est.estado[s]])
    # un rótulo por ciudad: (estadio donde se cuelga, texto, desplazamiento en puntos, lado)
    rotulos = [("BER", "Madrid (2)", (3, -11, "center")), ("CAM", "Barcelona (2)", (12, 7, "right")),
               ("LUZ", "Lisboa (2)", (-5, -3, "right")), ("CAR", "Sevilla", (5, 3, "left")),
               ("SMA", "Bilbao", (-3, 5, "right")), ("ANO", "San Sebastián", (4, 4, "left")),
               ("ROM", "Zaragoza", (0, -10, "center")), ("GCA", "Las Palmas", (0, -10, "center")),
               ("DRA", "Oporto", (-5, -3, "right")), ("HAS", "Casablanca", (-5, -6, "right")),
               ("RAB", "Rabat", (-5, 3, "right")), ("TAN", "Tánger", (5, -7, "left")), ("FES", "Fez", (5, -2, "left")),
               ("MRK", "Marrakech", (5, -2, "left")), ("AGA", "Agadir", (-5, -2, "right")),
               ("MES", "Valencia", (5, -3, "left")), ("BAL", "Vigo", (-5, -3, "right")),
               ("RIA", "A Coruña", (-4, 4, "right")), ("ROS", "Málaga", (5, -2, "left"))]
    for s, texto, (dx, dy, lado) in rotulos:
        ax.annotate(texto, (est.lon[s], est.lat[s]), xytext=(dx, dy), textcoords="offset points", fontsize=6.8,
                    ha=lado, zorder=5, color=TINTA if est.estado[s] != "retirado" else TINTA2,
                    path_effects=[withStroke(linewidth=1.8, foreground="white")])
    for estado, texto in (("confirmado", "Confirmado (18)"), ("candidato", "Candidato (2)"),
                          ("retirado", "Retirado (2)")):
        ax.scatter([], [], label=texto, **estilo[estado])
    ax.legend(loc="lower right", frameon=False, fontsize=7, labelspacing=0.4, handletextpad=0.2,
              borderaxespad=0.1)
    _titulos(fig, "18 estadios confirmados en tres\npaíses y dos continentes", letra=10, x=0.03)
    return _guardar(fig, "mapa_estadios.png", recortar=False)


# ------------------------------------------------------------------ esquemas dibujados
def cifras_clave():
    """Cuatro casillas con los números del resumen."""
    curva, sin_optimizar = _leer("curva.csv"), _leer("planes_sin_optimizar.csv")
    equilibrado, lleno = curva[curva.es_equilibrado].iloc[0], curva.iloc[-1]
    casillas = [(f"{_km(equilibrado.viaje_km)} km", "viajan los equipos en el\nplan que recomendamos"),
                (f"{_dec(equilibrado.asistencia / 1e6)} M", "de espectadores\nesperados"),
                (f"−{100 * (1 - equilibrado.viaje_km / sin_optimizar.viaje_km.mean()):.0f} %",
                 "de viaje frente a un plan\nhecho sin optimizar"),
                (f"{_dec(100 * equilibrado.asistencia / lleno.asistencia, 1)} %", "de la asistencia\nmáxima posible")]
    fig, ax = _lienzo(7.2, 1.35)
    hueco = 0.14
    ancho = (7.2 - hueco * (len(casillas) - 1)) / len(casillas)
    for i, (numero, texto) in enumerate(casillas):
        x = i * (ancho + hueco)
        _caja(ax, x, 0.0, ancho, 1.35, AZUL_CLARO, radio=0.1)
        ax.text(x + 0.16, 1.13, numero, fontsize=19, fontweight="bold", color=MARINO, va="top")
        ax.text(x + 0.16, 0.56, texto, fontsize=8.8, color=TINTA2, va="top", linespacing=1.3)
    return _guardar(fig, "cifras_clave.png")


def datos_y_supuestos():
    """Qué es dato real, qué es supuesto nuestro y qué es una decisión de modelado."""
    columnas = [
        ("Datos reales", "Salen de una fuente publicada", AZUL, AZUL_CLARO,
         ["Capacidad de los estadios", "Lista de sedes y su estado", "Fechas: 13 de junio a 21 de julio",
          "48 selecciones y dieciseisavos", "3 partidos del centenario en\nSudamérica, el 8 y el 9 de junio",
          "Grupos del centenario: juegan\nel 15-16 y el 21-22 de junio", "Máximo de 20 estadios",
          "Asistencia de 2026:\n99,7 % de asientos ocupados"]),
        ("Supuestos nuestros", "Los fijamos nosotros: no están publicados", NARANJA, NARANJA_CLARO,
         ["12 grupos de 4, como en 2026", "Un partido por ciudad y día", "3 días entre partidos por estadio",
          "Calendario de 6 slots", "Los anfitriones debutan\nel 13 o el 14 de junio", "Los anfitriones juegan en casa",
          "Los tres sudamericanos\nson cabezas de serie",
          "Los 18 confirmados reciben grupo", "Máximo de 80.000 entradas sin\ncabeza de serie",
          "En 2030 se llena igual que en 2026", "Balaídos: 40.000 asientos"]),
        ("Decisiones de modelado", "Simplificaciones para poder resolverlo", VERDE_AGUA, VERDE_CLARO,
         ["Cada grupo juega en dos\nestadios (su hub)", "Grupos por tipo, no por nombre",
          "Viaje = trayectos de los equipos\nentre sus dos estadios", "Distancias en línea recta"]),
    ]
    ancho, alto, hueco, cuerpo = 7.2, 4.92, 0.14, 3.54
    col = (ancho - 2 * hueco) / 3
    fig, ax = _lienzo(ancho, alto)
    arriba = alto - 0.02
    for i, (cabecera, debajo, color, claro, cosas) in enumerate(columnas):
        x = i * (col + hueco)
        _caja(ax, x, arriba - 0.62 - cuerpo, col, 0.62 + cuerpo, claro, radio=0.1)
        _caja(ax, x, arriba - 0.62, col, 0.62, color, radio=0.1)
        ax.add_patch(Rectangle((x, arriba - 0.62), col, 0.2, facecolor=color, edgecolor="none", zorder=1))
        ax.text(x + 0.14, arriba - 0.13, cabecera, fontsize=11, fontweight="bold", color="white", va="top", zorder=3)
        ax.text(x + 0.14, arriba - 0.4, debajo, fontsize=7.4, color="white", va="top", zorder=3)
        y = arriba - 0.62 - 0.17
        for cosa in cosas:
            ax.scatter([x + 0.2], [y - 0.065], s=13, color=color, zorder=3)
            ax.text(x + 0.33, y, cosa, fontsize=8.4, va="top", linespacing=1.25, zorder=3)
            y -= 0.265 + 0.15 * cosa.count("\n")
    _caja(ax, 0, 0.0, ancho, 0.52, GRIS_CLARO, radio=0.1)
    ax.text(0.16, 0.26, "Resultados del modelo", fontsize=8.8, fontweight="bold", va="center")
    ax.text(1.72, 0.26, "Los kilómetros y los espectadores de las secciones 5 y 6 los calcula el modelo:\n"
            "no son datos oficiales ni previsiones.", fontsize=8.2, color=TINTA2, va="center", linespacing=1.25)
    return _guardar(fig, "datos_y_supuestos.png")


def hub():
    """Por qué un grupo en dos estadios hace siempre cuatro viajes."""
    jornadas = [("Jornada 1", [("A", "B"), ("C", "D")], set()),
                ("Jornada 2", [("A", "C"), ("B", "D")], {"C", "B"}),
                ("Jornada 3", [("A", "D"), ("B", "C")], {"D", "C"})]
    plan = _leer("plan_equilibrado.csv")
    espana = plan[plan.grupo == "ESP"].iloc[0]
    fig, ax = _lienzo(7.2, 4.05)
    panel, hueco, izquierda = 1.82, 0.72, 0.12
    for i, (nombre, partidos, han_viajado) in enumerate(jornadas):
        x = izquierda + i * (panel + hueco)
        ax.text(x + panel / 2, 3.18, nombre, fontsize=10.5, fontweight="semibold", ha="center")
        for j, (uno, otro) in enumerate(partidos):
            y = 2.05 - j * 1.02
            _caja(ax, x, y, panel, 0.9, GRIS_CLARO)
            ax.text(x + 0.12, y + 0.76, f"Estadio {j + 1}", fontsize=7.8, color=TINTA2, va="center")
            for k, equipo in enumerate((uno, otro)):
                cx = x + panel / 2 + (-0.36 if k == 0 else 0.36)
                viaja = equipo in han_viajado
                ax.scatter([cx], [y + 0.36], s=560, zorder=3, facecolor=NARANJA if viaja else "white",
                           edgecolor=NARANJA if viaja else GRIS, linewidth=1.2)
                ax.text(cx, y + 0.355, equipo, fontsize=11, fontweight="bold", ha="center", va="center", zorder=4,
                        color="white" if viaja else TINTA)
            ax.text(x + panel / 2, y + 0.355, "–", fontsize=11, ha="center", va="center", color=TINTA2)
        if i < 2:
            x0 = x + panel + 0.08
            ax.add_patch(FancyArrowPatch((x0, 1.94), (x0 + hueco - 0.16, 1.94), arrowstyle="-|>", mutation_scale=13,
                                         color=NARANJA, linewidth=1.6, zorder=3))
            ax.text(x0 + (hueco - 0.16) / 2, 2.12, "2 viajes", fontsize=8.6, fontweight="semibold", ha="center")
    ax.scatter([izquierda + 0.12], [0.74], s=150, facecolor=NARANJA, edgecolor=NARANJA, zorder=3)
    ax.text(izquierda + 0.3, 0.74, "equipo que ha cambiado de estadio para jugar ese partido", fontsize=8.6,
            va="center", color=TINTA2)
    _caja(ax, 0, 0.0, 7.2, 0.5, AZUL_CLARO)
    ax.text(0.16, 0.25, "Total: 2 + 2 = 4 viajes, se juegue en el orden que se juegue.   Ejemplo, el grupo de "
            f"España: 4 viajes × {_km(espana.distancia_km)} km = {_km(espana.viaje_km)} km.", fontsize=8.7,
            va="center")
    _titulos(fig, "Un grupo en dos estadios hace siempre 4 viajes",
             "Cuatro equipos (A, B, C y D), dos estadios y tres jornadas. En cada jornada hay un partido en cada "
             "estadio.")
    return _guardar(fig, "hub.png")


def slots():
    """La plantilla del calendario: un grupo del slot t juega los días 12+t, 18+t y 24+t de junio."""
    fig = plt.figure(figsize=(7.2, 2.95))
    ax = fig.add_axes([0.255, 0.04, 0.735, 0.5])
    for t in range(1, 7):
        for dia in range(1, 19):
            juega = (dia - t) % 6 == 0
            ax.add_patch(Rectangle((dia - 0.46, t - 0.4), 0.92, 0.8, facecolor=AZUL if juega else GRIS_CLARO,
                                   edgecolor="none"))
            if juega:
                ax.text(dia, t, f"J{(dia - t) // 6 + 1}", fontsize=7.6, color="white", ha="center", va="center",
                        fontweight="semibold")
    ax.set_xlim(0.4, 18.6)
    ax.set_ylim(6.55, 0.45)
    ax.set_xticks(range(1, 19), [str(12 + dia) for dia in range(1, 19)])
    ax.set_yticks(range(1, 7), [f"Slot {t}" for t in range(1, 7)])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.set_xlabel("Día de junio de 2030", labelpad=6)
    ax.xaxis.set_label_position("top")
    # a la izquierda: qué grupos tienen ya su slot
    for desde, hasta, clase, texto in ((1, 2, "anfitrion", "Debutan los\nanfitriones"),
                                       (3, 4, "centenario", "Grupos del\ncentenario"),
                                       (5, 6, None, "Solo grupos\nnormales")):
        if clase:
            ax.plot([-0.118, -0.118], [desde - 0.4, hasta + 0.4], color=COLOR_CLASE[clase], linewidth=3,
                    solid_capstyle="butt", transform=ax.get_yaxis_transform(), clip_on=False)
        ax.text(-0.135, (desde + hasta) / 2, texto, fontsize=8.6, ha="right", va="center", linespacing=1.25,
                color=TINTA if clase else TINTA2, transform=ax.get_yaxis_transform())
    _titulos(fig, "Cada slot juega cada seis días, y seis grupos ya tienen fecha",
             "J1, J2 y J3 son las tres jornadas. En cada slot juegan dos grupos. Los grupos normales pueden ir "
             "en cualquier slot;\nlos de los anfitriones, en el 1 o el 2, y los del centenario, en el 3 o el 4.")
    return _guardar(fig, "slots.png")


# ------------------------------------------------------------------------------ datos
def capacidades(B=80000):
    """Capacidad de los 22 estadios, por país. Figura de media página de ancho."""
    est = _estadios()
    color = {"confirmado": AZUL, "candidato": NARANJA, "retirado": GRIS}
    fig = plt.figure(figsize=(3.6, 4.1))
    ax = fig.add_axes([0.345, 0.125, 0.6, 0.715])
    y, marcas, textos = 0.0, [], []
    for pais in ("ES", "MA", "PT"):
        bloque = est[est.pais == pais].sort_values("capacidad", ascending=False)
        for s, fila in bloque.iterrows():
            ax.barh(y, fila.capacidad, height=0.66, color=color[fila.estado])
            ax.text(fila.capacidad + 1500, y, _km(fila.capacidad) + ("*" if s == "BAL" else ""), fontsize=6.3,
                    va="center", color=TINTA2, zorder=3, bbox=dict(facecolor="white", edgecolor="none", pad=0.4))
            marcas.append(y)
            textos.append(NOMBRE[s].split(" (")[0] if s not in ("TAN", "MRK", "AGA", "FES") else NOMBRE[s])
            y += 1
        y += 0.7
    ax.axvline(B, color=TINTA2, linewidth=0.9, linestyle=(0, (4, 3)), zorder=0)
    ax.set_yticks(marcas, textos, fontsize=6.8)
    ax.set_ylim(y - 1.1, -0.7)
    ax.set_xlim(0, 139000)
    ax.set_xticks([0, 40000, 80000, 120000])
    ax.tick_params(axis="x", labelsize=6.8)
    ax.tick_params(axis="y", length=0, pad=2)
    ax.spines["left"].set_visible(False)
    _miles(ax)
    cuadros = [Rectangle((0, 0), 1, 1, color=color[k]) for k in ("confirmado", "candidato", "retirado")]
    fig.legend(cuadros, ["Confirmado", "Candidato", "Retirado"], loc="lower left", bbox_to_anchor=(0.02, 0.0),
               ncol=3, frameon=False, fontsize=6.8, handlelength=1.0, columnspacing=1.0, handletextpad=0.4)
    _titulos(fig, f"Solo {int((est.capacidad > B).sum())} estadios pasan de\n{_km(B)} asientos", letra=10, x=0.03)
    return _guardar(fig, "capacidades.png", recortar=False)


# ------------------------------------------------------------------------- resultados
def curva():
    """Los planes eficientes: viaje frente a asistencia, con los tres planes de referencia."""
    tabla = _leer("curva.csv")
    equilibrado, corto, lleno = tabla[tabla.es_equilibrado].iloc[0], tabla.iloc[0], tabla.iloc[-1]
    fig = plt.figure(figsize=(7.2, 3.95))
    ax = fig.add_axes([0.08, 0.135, 0.9, 0.635])
    y = tabla.asistencia / 1e6
    ax.plot(tabla.viaje_km, y, "-", color=GRIS, linewidth=1.6, zorder=2)
    ax.scatter(tabla.viaje_km, y, s=20, color=GRIS, edgecolor="white", linewidth=0.8, zorder=3)
    rotulos = ((corto, "Menos viaje", (11, -4), "left"), (equilibrado, "Equilibrado (recomendado)", (10, -14), "left"),
               (lleno, "Estadios más llenos", (-4, -26), "right"))
    for fila, nombre, desplazar, lado in rotulos:
        ax.scatter([fila.viaje_km], [fila.asistencia / 1e6], s=95, color=AZUL, edgecolor="white", linewidth=1.5,
                   zorder=4)
        ax.annotate(nombre, (fila.viaje_km, fila.asistencia / 1e6), xytext=desplazar, textcoords="offset points",
                    fontsize=9.3, fontweight="semibold", ha=lado, va="center")
        ax.annotate(f"{_km(fila.viaje_km)} km · {_dec(fila.asistencia / 1e6)} M",
                    (fila.viaje_km, fila.asistencia / 1e6), xytext=(desplazar[0], desplazar[1] - 13),
                    textcoords="offset points", fontsize=8.6, color=TINTA2, ha=lado, va="center")
    barato = 1000 * (equilibrado.viaje_km - tabla.viaje_km.iloc[2]) / (equilibrado.asistencia - tabla.asistencia.iloc[2])
    caro = 1000 * (lleno.viaje_km - equilibrado.viaje_km) / (lleno.asistencia - equilibrado.asistencia)
    ax.text((corto.viaje_km + equilibrado.viaje_km) / 2 + 80, (corto.asistencia + equilibrado.asistencia) / 2e6 - 0.075,
            f"Hasta el plan equilibrado, barato:\nunos {barato:.0f} km por cada 1.000 espectadores más",
            fontsize=8.4, color=TINTA2, ha="left", va="center", linespacing=1.3)
    ax.text(equilibrado.viaje_km + 0.62 * (lleno.viaje_km - equilibrado.viaje_km), equilibrado.asistencia / 1e6 - 0.17,
            f"Después del plan equilibrado, caro:\nunos {caro:.0f} km por cada 1.000 espectadores más",
            fontsize=8.4, color=TINTA2, ha="center", va="center", linespacing=1.3)
    ax.set_xlabel("Viaje total de los equipos (km)")
    ax.set_ylabel("Asistencia esperada (millones)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _pos: _dec(v, 1)))
    ax.set_ylim(y.min() - 0.1, y.max() + 0.05)
    ax.grid(True)
    ax.set_axisbelow(True)
    _miles(ax)
    _titulos(fig, f"El plan equilibrado mantiene el {_dec(100 * equilibrado.asistencia / lleno.asistencia, 1)} % de la "
             f"asistencia máxima\ncon un {100 * (1 - equilibrado.viaje_km / lleno.viaje_km):.0f} % menos de viaje",
             f"Cada punto es uno de los {len(tabla)} planes eficientes: ningún otro plan tiene más público con "
             "menos viaje.")
    return _guardar(fig, "curva.png")


def calendario():
    """El plan equilibrado, estadio por estadio y día por día. Cada casilla es un partido de un grupo."""
    partidos, est = _leer("partidos_equilibrado.csv"), _estadios()
    plan = _leer("plan_equilibrado.csv").set_index("grupo")
    orden = [s for pais in ("ES", "PT", "MA") for s in est.index[est.pais == pais] if s in set(partidos.estadio)]
    dias = range(1, int(partidos.dia.max()) + 1)
    fig = plt.figure(figsize=(7.2, 5.6))
    ax = fig.add_axes([0.255, 0.172, 0.735, 0.605])
    for i, s in enumerate(orden):
        for dia in dias:
            ax.add_patch(Rectangle((dia - 0.46, i - 0.4), 0.92, 0.8, facecolor="#f7f6f3", edgecolor="none"))
    for p in partidos.drop_duplicates(["estadio", "dia"]).itertuples():
        clase = CLASE[plan.tipo[p.grupo]]
        ax.add_patch(Rectangle((p.dia - 0.46, orden.index(p.estadio) - 0.4), 0.92, 0.8,
                               facecolor=COLOR_CLASE[clase], edgecolor="none"))
        ax.text(p.dia, orden.index(p.estadio), p.grupo, fontsize=6.6, color="white", ha="center", va="center",
                fontweight="semibold")
    anterior = None
    for i, s in enumerate(orden):                         # un pequeño hueco entre países
        if anterior and est.pais[s] != anterior:
            ax.axhline(i - 0.5, color="white", linewidth=5)
        anterior = est.pais[s]
    # última fila: cuántos partidos hay cada día
    por_dia = partidos.groupby("dia").size()
    for dia in dias:
        ax.text(dia, len(orden) + 0.15, str(por_dia[dia]), fontsize=7.6, ha="center", va="center",
                color=TINTA if por_dia[dia] == 4 else NARANJA, fontweight="semibold")
    ax.text(-0.02, len(orden) + 0.15, "Partidos ese día", transform=ax.get_yaxis_transform(), fontsize=8.5,
            ha="right", va="center", color=TINTA2)
    ax.set_xlim(0.4, len(dias) + 0.6)
    ax.set_ylim(len(orden) + 0.6, -0.55)
    ax.set_xticks(list(dias), [str(12 + dia) for dia in dias])
    ax.set_yticks(range(len(orden)), [NOMBRE[s] for s in orden])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for lado in ax.spines.values():
        lado.set_visible(False)
    ax.set_xlabel("Día de junio de 2030", labelpad=6)
    ax.xaxis.set_label_position("top")
    # clave de las etiquetas: son grupos, no equipos
    clave = fig.add_axes([0, 0, 1, 0.143])
    clave.set_xlim(0, 7.2)
    clave.set_ylim(0, 0.8)
    clave.axis("off")
    _caja(clave, 0, 0.0, 7.2, 0.8, GRIS_CLARO, radio=0.08)
    for x, clase, texto in ((0.16, "anfitrion", "ESP, POR, MAR: los grupos de\nEspaña, Portugal y Marruecos"),
                            (2.56, "centenario", "C1, C2, C3: los tres grupos\ndel centenario"),
                            (4.86, "normal", "N1 a N6: los seis\ngrupos normales")):
        clave.add_patch(Rectangle((x, 0.42), 0.2, 0.2, facecolor=COLOR_CLASE[clase], edgecolor="none"))
        clave.text(x + 0.3, 0.53, texto, fontsize=8.2, va="center", linespacing=1.25)
    clave.text(0.16, 0.17, "Cada etiqueta es un grupo entero, con sus cuatro selecciones, no un equipo. El número "
               "solo sirve para contarlos.", fontsize=8.2, color=TINTA2, va="center")
    _titulos(fig, "Plan equilibrado: qué grupo juega en cada estadio y cada día",
             "Cada casilla es un partido. Ningún estadio repite antes de tres días, y en Madrid, Barcelona y "
             "Lisboa\nnunca hay dos partidos el mismo día.")
    return _guardar(fig, "calendario.png")


# ------------------------------------------------------------------------ experimentos
def constraints():
    """Qué pasa al desactivar cada constraint: cuánto cambia el viaje mínimo y qué reglas se incumplen."""
    tabla = _leer("constraints_desactivadas.csv")
    base = int(_leer("curva.csv").viaje_km.iloc[0] + 0.5)
    explicacion = {     # lo que le pasa al plan que sale sin esa constraint
        "(1)": "El plan pierde el sentido: no coloca los grupos que hay",
        "(2)": "Mismo viaje, pero el calendario queda descompensado",
        "(3)": "Mismo viaje, pero {n} estadios repiten sin descansar",
        "(5)": "Deja {vacios} estadios confirmados sin partidos",
        "(6)": "Deja {vacios} estadios confirmados sin partidos",
        "(8)": "Dos partidos el mismo día en Madrid, Barcelona y Lisboa",
        "(9)": "Mismo viaje, pero hay anfitriones que no juegan en casa",
        "(13)": "Mismo viaje, pero hay grupos que no juegan en sus fechas",
    }
    fig = plt.figure(figsize=(7.2, 4.0))
    ax = fig.add_axes([0.355, 0.165, 0.2, 0.635])
    cuantas = {ROJO: 0, NARANJA: 0, GRIS: 0}
    for i, fila in enumerate(tabla.itertuples()):
        if fila.reglas_que_incumple == 0 and fila.diferencia_km == 0:
            color, texto = GRIS, "No cambia nada"
        else:
            color = ROJO if fila.diferencia_km != 0 else NARANJA
            texto = explicacion[fila.constraint].format(n=fila.reglas_que_incumple, vacios=18 - fila.estadios)
        cuantas[color] += 1
        ax.barh(i, fila.diferencia_km, height=0.6, color=VERDE, alpha=0.75)
        ax.text(fila.diferencia_km - 110, i, "0 km" if fila.diferencia_km == 0 else _con_signo(fila.diferencia_km) + " km",
                fontsize=8.4, va="center", ha="right")
        ax.scatter([1.09], [i], s=42, marker="s", color=color, transform=ax.get_yaxis_transform(), clip_on=False)
        ax.text(1.15, i, texto, fontsize=8.4, va="center", transform=ax.get_yaxis_transform(),
                color=TINTA2 if color == GRIS else TINTA)
    ax.axvline(0, color=TINTA2, linewidth=0.9)
    ax.set_yticks(range(len(tabla)), [f"{f.constraint} {f.nombre}" for f in tabla.itertuples()])
    ax.set_ylim(len(tabla) - 0.4, -0.6)
    ax.set_xlim(-7400, 0)
    ax.set_xticks([-4000, 0])
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    _miles(ax)
    ax.set_xlabel("Cambio del viaje mínimo (km)")
    for color, texto in ((ROJO, "Sin ella cambia el viaje"),
                         (NARANJA, "Mismo viaje, pero el plan incumple la regla"),
                         (GRIS, "No cambia nada en el caso base")):
        ax.scatter([], [], s=42, marker="s", color=color, label=texto)
    ax.legend(loc="upper left", bbox_to_anchor=(-1.78, -0.2), ncol=3, frameon=False, fontsize=8.3,
              columnspacing=1.6, handletextpad=0.3)
    _titulos(fig, f"De las {len(tabla)} constraints, {cuantas[ROJO] + cuantas[NARANJA]} hacen falta y "
             f"{cuantas[GRIS]} no cambian nada en el caso base",
             "Desactivamos una constraint cada vez y volvemos a resolver. La barra es lo que cambia el viaje "
             f"mínimo,\nque en el caso base es de {_km(base)} km.")
    return _guardar(fig, "constraints.png")

def _barras_de_diferencia(ax, filas, x_texto):
    """Barras horizontales desde el cero: rojo añade viaje, verde lo ahorra. filas = (rótulo, valor o None, nota)."""
    for i, (rotulo, valor, nota) in enumerate(filas):
        if valor is None:
            ax.text(x_texto, i, nota, fontsize=8.4, color=TINTA2, va="center", style="italic")
            continue
        ax.barh(i, valor, height=0.6, color=ROJO if valor > 0 else VERDE, alpha=0.75)
        texto = "0 km" if valor == 0 else _con_signo(valor) + " km" + (f"  {nota}" if nota else "")
        ax.text(valor + (x_texto if valor >= 0 else -x_texto), i, texto, fontsize=8.4, va="center",
                ha="left" if valor >= 0 else "right")
    ax.axvline(0, color=TINTA2, linewidth=0.9)
    ax.set_yticks(range(len(filas)), [f[0] for f in filas])
    ax.set_ylim(len(filas) - 0.4, -0.6)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x")
    ax.set_axisbelow(True)
    _miles(ax)


def sedes():
    """Cuántos kilómetros cuesta o ahorra cada cambio en la lista de sedes."""
    tabla, sin = _leer("sedes.csv"), _leer("constraints_desactivadas.csv")
    base = int(tabla.viaje_km.iloc[0] + 0.5)
    ciudades = base - int(sin.viaje_km[sin.constraint == "(8)"].iloc[0] + 0.5)
    orden = ["Quitar Metropolitano y RCDE Stadium", "Añadir Valencia", "Añadir Vigo", "Añadir Valencia y Vigo",
             "Quitar Anoeta", "Volver a meter Málaga y A Coruña"]
    por_caso = tabla.set_index("caso")
    filas = [(caso, int(por_caso.viaje_km[caso] + 0.5) - base, "") for caso in orden]
    mayor = max(abs(valor) for _caso, valor, _nota in filas)
    fig = plt.figure(figsize=(7.2, 2.75))
    ax = fig.add_axes([0.42, 0.18, 0.56, 0.52])
    _barras_de_diferencia(ax, filas, 45)
    ax.set_xlim(-2000, 2000)
    ax.set_xlabel(f"Diferencia de viaje con el caso base de {_km(base)} km (km)")
    _titulos(fig, f"Ningún cambio en la lista de sedes mueve el viaje más de {_km(mayor)} km",
             "Viaje mínimo con cada lista menos el del caso base. Rojo: se viaja más. Verde: se viaja menos.\n"
             f"Para comparar, la regla de las ciudades vale {_km(ciudades)} km.")
    return _guardar(fig, "sedes.png")


def cada_estadio():
    """Viaje que añade (rojo) o que ahorra (verde) cada estadio."""
    tabla = _leer("quitar_un_estadio.csv")
    con_plan = tabla[tabla.hay_plan].sort_values("ahorro_km", ascending=False)
    filas = [(NOMBRE[f.quitado], int(math.floor(f.ahorro_km + 0.5)), "") for f in con_plan.itertuples()]
    filas += [(NOMBRE[f.quitado], None, "Sin él no hay ningún plan válido") for f in tabla[~tabla.hay_plan].itertuples()]
    primero = con_plan.iloc[0]
    fig = plt.figure(figsize=(7.2, 4.7))
    ax = fig.add_axes([0.3, 0.1, 0.68, 0.715])
    _barras_de_diferencia(ax, filas, 30)
    ax.set_xlim(-1500, 2000)
    ax.set_xlabel("Viaje que añade (+) o ahorra (−) tener ese estadio (km)")
    _titulos(fig, f"{NOMBRE[primero.quitado].split(' (')[0]} añade {_km(primero.ahorro_km)} km, más que ningún "
             "otro estadio", "Viaje mínimo con los 18 estadios menos el viaje mínimo sin cada uno de ellos.")
    return _guardar(fig, "cada_estadio.png")


# ------------------------------------------------------------------------------ todas
def dibujar_todas():
    """Dibuja todas las figuras del informe a partir de las tablas de resultados/."""
    return [cifras_clave(), mapa_de_estadios(), capacidades(), datos_y_supuestos(), slots(), hub(), curva(),
            mapa_del_plan(), mapa_del_plan(nombre="portada.png", con_titulo=False), calendario(), constraints(),
            mapas_regla_ciudades(), sedes(), cada_estadio()]


if __name__ == "__main__":
    for ruta in dibujar_todas():
        print(ruta)
