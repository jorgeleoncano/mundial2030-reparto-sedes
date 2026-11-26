# ¿Dónde juega cada grupo? Reparto de sedes en la fase de grupos del Mundial 2030

Proyecto de Optimización y Simulación (Universidad Pontificia Comillas, ICAI), noviembre de 2026.
Autores: Jorge León Cano, Alejandro Royo-Villanova y Eduardo Tovar.

Un modelo lineal entero mixto decide, para cada uno de los 12 grupos del Mundial 2030, en qué
dos estadios juega sus partidos y qué días, de forma que los equipos viajen lo menos posible y
vaya el máximo de público.

![El plan equilibrado: cada línea es un grupo y une sus dos estadios](figuras/mapa_plan.png)

## Resultados

- El modelo tiene 4.608 variables binarias y 13 constraints, y se resuelve con Gurobi hasta el óptimo demostrado (gap 0).
- El plan con menos viaje necesita 10.134 km entre las 48 selecciones. Un plan que cumple las mismas reglas pero sin optimizar necesita de media 32.056 km, más del triple.
- El plan que recomendamos es el equilibrado: 11.484 km de viaje y 4,66 millones de espectadores. Mantiene el 97,6 % de la asistencia máxima posible con un 27 % menos de viaje que el plan que más llena los estadios.
- Además del caso base hay experimentos: qué pasa al quitar cada constraint, al quitar cada estadio, al cambiar las sedes o al cambiar la demanda.

Todo el detalle está en [`Informe_Mundial2030.pdf`](Informe_Mundial2030.pdf).

## Qué hay en esta carpeta

| Archivo | Contenido |
| --- | --- |
| `Informe_Mundial2030.pdf` | El informe |
| `mundial2030.ipynb` | Todo el código: datos, modelo en Pyomo, resolución y experimentos. Está ejecutado, así que se ven las salidas sin tener que lanzarlo |
| `figuras.py` | Dibuja las figuras del informe a partir de las tablas de `resultados/`. No resuelve nada |
| `datos/estadios.csv` | Los 22 estadios: ciudad, país, capacidad, coordenadas, estado y fuente de la capacidad |
| `datos/comprobacion_coordenadas.csv` | Coordenadas de nueve estadios de un conjunto de datos público, para comprobar las nuestras |
| `datos/contorno_mapa.csv` | Contornos de los países, solo para dibujar los mapas (Natural Earth, dominio público) |
| `resultados/` | Una tabla por experimento, y el plan, los estadios y los partidos de cada plan |
| `figuras/` | Las figuras del informe |

## Cómo ejecutarlo

```
pip install -r requirements.txt
jupyter notebook mundial2030.ipynb      # y después "Run All"
```

Al ejecutarlo se vuelven a crear las carpetas `resultados/` y `figuras/`, así que no pasa nada si se borran.

Tarda varios minutos, porque resuelve el modelo cientos de veces.

**El solver.** El notebook usa Gurobi, como en las prácticas, siempre con gap 0. Hace falta tenerlo
instalado con una licencia completa, como la académica. La licencia limitada que viene con
`pip install gurobipy` no sirve: admite 2.000 variables y el modelo tiene 4.608 binarias.

El notebook está ejecutado con Gurobi y Python 3.12.

## Del informe al notebook

El notebook va en el mismo orden que el informe y usa las mismas letras.

| Informe | Notebook |
| --- | --- |
| Sección 3: datos | Parte 1 |
| Secciones 4.2 y 4.3: sets y parameters | Parte 2, función `crear_datos` |
| Secciones 4.4 a 4.6: variables, objective function y constraints (1) a (13) | Parte 3, función `crear_modelo`; las constraints se llaman `c1` a `c13` |
| Sección 4.7: dos objetivos, resolución por pasos y objective function conjunta | Parte 4, funciones `resolver_por_pasos` y `resolver_equilibrado` |
| Sección 5: resultados | Parte 5 |
| Sección 6: experimentos | Parte 6 |

Los nombres son los del informe sin superíndices ni subíndices: `SF` es el set de estadios
comprometidos, `Ps` las parejas que contienen el estadio s, `KH` los tipos de los anfitriones,
`PH` sus parejas, `W` las ventanas de descanso, `Tk` los slots de cada tipo de grupo, `Sc` y `Sm` los estadios de un país y de un área
metropolitana, y `NSLOT`, `GMAX`, `NMIN`, `NMAX` y `HMIN` los parameters con superíndice. Los cuatro números de
la objective function conjunta son `zmin`, `zmax`, `fmin` y `fmax`.
