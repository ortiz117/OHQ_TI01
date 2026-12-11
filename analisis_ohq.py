"""
Análisis de la felicidad del grupo TI701
Oxford Happiness Questionnaire (OHQ-29) — Taller de Investigación 1, ITESS

Autor: Isaac Ortiz Arias (TI23110372)

Qué hace este programa:
  1. Lee las respuestas limpias del cuestionario (datos/ohq_resultados_limpio.csv).
  2. Calcula el puntaje de felicidad de cada persona (promedio de sus 29 respuestas).
  3. Saca las estadísticas del grupo, la confiabilidad del test, las comparaciones
     por género, trabajo y beca, la covarianza y la correlación.
  4. Guarda las tablas (CSV), un resumen (JSON) y las gráficas (PNG) en la carpeta resultados/.

Cómo se usa:
  pip install -r requirements.txt
  python analisis_ohq.py                      # usa datos/ohq_resultados_limpio.csv
  python analisis_ohq.py otro_archivo.csv     # o el archivo que le indiques

Nota sobre las preguntas inversas: el OHQ tiene 12 preguntas escritas "al revés"
(1, 5, 6, 10, 13, 14, 19, 23, 24, 27, 28 y 29). En este grupo los compañeros ya las
invirtieron al contestar, así que aquí NO se vuelven a invertir.
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

# ---------------------------------------------------------------- configuración
ARCHIVO = sys.argv[1] if len(sys.argv) > 1 else os.path.join("datos", "ohq_resultados_limpio.csv")
SALIDA = "resultados"
FIGS = os.path.join(SALIDA, "figuras")
TABLAS = os.path.join(SALIDA, "tablas")
os.makedirs(FIGS, exist_ok=True)
os.makedirs(TABLAS, exist_ok=True)

PREGUNTAS = [f"item_{i:02d}" for i in range(1, 30)]
INVERSAS = [1, 5, 6, 10, 13, 14, 19, 23, 24, 27, 28, 29]   # solo para marcarlas en la gráfica
AZUL, NARANJA, GRIS = "#1F4FD8", "#E8832A", "#8A94A6"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})


def guardar_fig(fig, nombre):
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, nombre), dpi=200)
    plt.close(fig)


def nivel(v):
    """Interpretación del puntaje según Hills y Argyle (2002)."""
    if v < 2: return "No feliz"
    if v < 3: return "Algo infeliz"
    if v < 4: return "Ni feliz ni infeliz"
    if v == 4: return "Moderadamente feliz"
    if v < 5: return "Bastante feliz"
    if v < 6: return "Muy feliz"
    return "Demasiado feliz"


NIVELES = ["No feliz", "Algo infeliz", "Ni feliz ni infeliz", "Moderadamente feliz",
           "Bastante feliz", "Muy feliz", "Demasiado feliz"]

# ---------------------------------------------------------------- 1. leer datos y puntaje
df = pd.read_csv(ARCHIVO)
respuestas = df[PREGUNTAS]
df["felicidad"] = respuestas.mean(axis=1)          # promedio de las respuestas válidas
df["preguntas_contestadas"] = respuestas.notna().sum(axis=1)
y = df["felicidad"]
n = len(y)
resumen = {}

# ---------------------------------------------------------------- 2. estadísticas del grupo
media, de = y.mean(), y.std(ddof=1)
ic = stats.t.interval(0.95, n - 1, loc=media, scale=de / np.sqrt(n))
resumen["grupo"] = {
    "personas": n, "media": media, "mediana": y.median(), "varianza": y.var(ddof=1),
    "desviacion_estandar": de, "minimo": y.min(), "maximo": y.max(),
    "cuartil_1": y.quantile(0.25), "cuartil_3": y.quantile(0.75),
    "ic95_inferior": ic[0], "ic95_superior": ic[1],
    "shapiro_p": stats.shapiro(y).pvalue,          # ¿se parece a una normal?
}
# ¿El grupo es distinto de una persona promedio (4) o de la mitad de la escala (3.5)?
for ref in (4.0, 3.5):
    t = stats.ttest_1samp(y, ref)
    resumen[f"comparado_con_{ref}"] = {"t": t.statistic, "p": t.pvalue, "diferencia": media - ref}

# ---------------------------------------------------------------- 3. niveles de felicidad
df["nivel"] = y.map(nivel)
conteo = df["nivel"].value_counts().reindex(NIVELES).fillna(0).astype(int)
tabla_niveles = pd.DataFrame({"personas": conteo, "porcentaje": (conteo / n * 100).round(1)})
tabla_niveles.to_csv(os.path.join(TABLAS, "niveles.csv"), encoding="utf-8")

# ---------------------------------------------------------------- 4. confiabilidad
def alfa_cronbach(datos):
    datos = datos.dropna()
    k = datos.shape[1]
    return k / (k - 1) * (1 - datos.var(ddof=1).sum() / datos.sum(axis=1).var(ddof=1)), len(datos)


alfa, n_completos = alfa_cronbach(respuestas)
error_medida = de * np.sqrt(1 - alfa)                # margen de error de cada puntaje
diferencia_minima = 1.96 * np.sqrt(2) * error_medida  # para decir que dos personas son distintas
resumen["confiabilidad"] = {"alfa_cronbach": alfa, "personas_con_todo_contestado": n_completos,
                            "error_de_medida": error_medida, "diferencia_minima_entre_personas": diferencia_minima}

# ---------------------------------------------------------------- 5. resultados por persona
df["z"] = (y - media) / de
df["percentil"] = y.rank(pct=True) * 100
df["lugar"] = y.rank(ascending=False, method="min").astype(int)
personas = df[["id_participante", "genero", "edad", "trabaja", "beca", "promedio_general",
               "preguntas_contestadas", "felicidad", "z", "percentil", "lugar", "nivel"]].sort_values("lugar")
personas.round(3).to_csv(os.path.join(TABLAS, "personas.csv"), index=False, encoding="utf-8")

parejas = [(a, b) for i, a in enumerate(y) for b in y[i + 1:]]
resumen["parejas"] = {"total": len(parejas),
                      "con_diferencia_real": int(sum(abs(a - b) >= diferencia_minima for a, b in parejas))}

# ---------------------------------------------------------------- 6. comparación por grupos
filas = []


def comparar(columna, a, b):
    ga, gb = df.loc[df[columna] == a, "felicidad"], df.loc[df[columna] == b, "felicidad"]
    t = stats.ttest_ind(ga, gb, equal_var=False)                # t de Welch
    u = stats.mannwhitneyu(ga, gb, alternative="two-sided")     # U de Mann-Whitney
    de_comb = np.sqrt(((len(ga) - 1) * ga.var(ddof=1) + (len(gb) - 1) * gb.var(ddof=1)) / (len(ga) + len(gb) - 2))
    g = (ga.mean() - gb.mean()) / de_comb * (1 - 3 / (4 * (len(ga) + len(gb)) - 9))  # g de Hedges
    filas.append({"variable": columna, "grupo_a": a, "n_a": len(ga), "media_a": ga.mean(),
                  "grupo_b": b, "n_b": len(gb), "media_b": gb.mean(), "diferencia": ga.mean() - gb.mean(),
                  "p_welch": t.pvalue, "p_mann_whitney": u.pvalue, "g_hedges": g})


comparar("genero", "Femenino", "Masculino")
comparar("trabaja", "Si", "No")
comparar("beca", "Si", "No")
tabla_grupos = pd.DataFrame(filas).round(4)
tabla_grupos.to_csv(os.path.join(TABLAS, "comparacion_grupos.csv"), index=False, encoding="utf-8")
resumen["comparacion_grupos"] = tabla_grupos.to_dict("records")

# ---------------------------------------------------------------- 7. covarianza y correlación
variables = df[["felicidad", "promedio_general", "edad"]].rename(
    columns={"felicidad": "Felicidad", "promedio_general": "Promedio", "edad": "Edad"})
covarianza, correlacion = variables.cov(), variables.corr()
covarianza.round(4).to_csv(os.path.join(TABLAS, "covarianza.csv"), encoding="utf-8")
correlacion.round(4).to_csv(os.path.join(TABLAS, "correlacion.csv"), encoding="utf-8")
resumen["relaciones"] = {}
for col, nombre in (("promedio_general", "promedio"), ("edad", "edad")):
    par = df[[col, "felicidad"]].dropna()
    sp, pe = stats.spearmanr(par[col], par["felicidad"]), stats.pearsonr(par[col], par["felicidad"])
    resumen["relaciones"][nombre] = {"personas": len(par), "covarianza": par.cov().iloc[0, 1],
                                     "pearson": pe.statistic, "p_pearson": pe.pvalue,
                                     "spearman": sp.statistic, "p_spearman": sp.pvalue}

# ---------------------------------------------------------------- 8. promedio por pregunta
preguntas = pd.DataFrame({"pregunta": range(1, 30), "inversa": [i in INVERSAS for i in range(1, 30)],
                          "promedio": respuestas.mean().values, "desviacion": respuestas.std(ddof=1).values})
preguntas.round(3).to_csv(os.path.join(TABLAS, "preguntas.csv"), index=False, encoding="utf-8")
orden = preguntas.sort_values("promedio")
resumen["preguntas_mas_bajas"] = orden.head(4).round(2).to_dict("records")
resumen["preguntas_mas_altas"] = orden.tail(4).round(2).to_dict("records")

with open(os.path.join(SALIDA, "resumen.json"), "w", encoding="utf-8") as f:
    json.dump(resumen, f, indent=2, ensure_ascii=False, default=float)

# ---------------------------------------------------------------- 9. gráficas
# 9.1 cómo se reparte la felicidad
fig, ax = plt.subplots(figsize=(7.2, 3.8))
ax.hist(y, bins=np.arange(2.5, 5.51, 0.25), color=AZUL, edgecolor="white")
ax.axvline(media, color=NARANJA, lw=2, label=f"Media = {media:.2f}")
ax.axvline(4, color=GRIS, ls="--", lw=1.5, label="Persona promedio = 4")
ax.set_xlabel("Felicidad (escala 1 a 6)"); ax.set_ylabel("Número de estudiantes"); ax.legend(frameon=False)
guardar_fig(fig, "01_distribucion.png")

# 9.2 cada persona ordenada
o = personas.sort_values("felicidad")
fig, ax = plt.subplots(figsize=(7.2, 5.6))
ax.barh(o["id_participante"], o["felicidad"], color=[AZUL if v >= media else GRIS for v in o["felicidad"]])
ax.axvline(media, color=NARANJA, lw=2, label=f"Media del grupo = {media:.2f}")
ax.set_xlim(1, 6); ax.set_xlabel("Felicidad (escala 1 a 6)"); ax.legend(frameon=False, loc="lower right")
ax.tick_params(axis="y", labelsize=8)
guardar_fig(fig, "02_ranking.png")


# 9.3 a 9.5 comparación por género, trabajo y beca
def barras(columna, grupos, etiquetas, titulo, archivo):
    fig, ax = plt.subplots(figsize=(6.2, 4))
    for i, (g, lab, color) in enumerate(zip(grupos, etiquetas, (NARANJA, AZUL))):
        x = df.loc[df[columna] == g, "felicidad"]
        error = stats.sem(x) * stats.t.ppf(0.975, len(x) - 1)
        ax.bar(i, x.mean(), color=color, width=0.55)
        ax.errorbar(i, x.mean(), yerr=error, color="#222", capsize=6, lw=1.5)
        ax.scatter(np.random.default_rng(2).normal(i, 0.06, len(x)), x, color="white", edgecolor="#222", s=22, zorder=3)
        ax.text(i, 0.15, f"n = {len(x)}\nmedia {x.mean():.2f}", ha="center", va="bottom", color="white", fontweight="bold")
    ax.axhline(media, color=GRIS, ls="--", lw=1.2)
    ax.set_xticks(range(len(grupos))); ax.set_xticklabels(etiquetas)
    ax.set_ylim(0, 6); ax.set_ylabel("Felicidad (1 a 6)"); ax.set_title(titulo)
    guardar_fig(fig, archivo)


barras("genero", ["Femenino", "Masculino"], ["Mujeres", "Hombres"], "Felicidad según el género", "03_genero.png")
barras("trabaja", ["Si", "No"], ["Trabajan", "No trabajan"], "Felicidad según si trabajan o no", "04_trabajo.png")
barras("beca", ["Si", "No"], ["Con beca", "Sin beca"], "Felicidad según si tienen beca o no", "05_beca.png")

# 9.6 niveles de felicidad
presentes = [k for k in NIVELES if conteo[k] > 0]
fig, ax = plt.subplots(figsize=(6.6, 3.6))
barras_h = ax.barh(presentes[::-1], conteo[presentes][::-1], color=AZUL)
for r, v in zip(barras_h, conteo[presentes][::-1]):
    ax.text(v + 0.15, r.get_y() + r.get_height() / 2, f"{v}  ({v / n * 100:.0f} %)", va="center")
ax.set_xlim(0, conteo.max() + 3); ax.set_xlabel("Número de estudiantes")
guardar_fig(fig, "06_niveles.png")

# 9.7 promedio de calificaciones y felicidad, separando beca
fig, ax = plt.subplots(figsize=(6.4, 4))
for g, lab, color in (("Si", "Con beca", AZUL), ("No", "Sin beca", NARANJA)):
    z = df[(df["beca"] == g) & df["promedio_general"].notna()]
    ax.scatter(z["promedio_general"], z["felicidad"], color=color, s=38, label=lab, alpha=0.85)
ax.set_xlabel("Promedio de calificaciones"); ax.set_ylabel("Felicidad (1 a 6)"); ax.legend(frameon=False)
guardar_fig(fig, "07_promedio_y_felicidad.png")

# 9.8 edad y felicidad, separando trabajo
fig, ax = plt.subplots(figsize=(6.4, 4))
for g, lab, color in (("Si", "Trabaja", NARANJA), ("No", "No trabaja", AZUL)):
    z = df[df["trabaja"] == g]
    ax.scatter(z["edad"], z["felicidad"], color=color, s=38, label=lab, alpha=0.85)
ax.set_xlabel("Edad (años)"); ax.set_ylabel("Felicidad (1 a 6)"); ax.legend(frameon=False)
guardar_fig(fig, "08_edad_y_felicidad.png")

# 9.9 promedio de cada pregunta
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.bar(preguntas["pregunta"], preguntas["promedio"], color=[NARANJA if r else AZUL for r in preguntas["inversa"]])
ax.axhline(media, color=GRIS, ls="--", lw=1.2)
ax.set_xticks(preguntas["pregunta"]); ax.tick_params(axis="x", labelsize=7); ax.set_ylim(1, 6)
ax.set_xlabel("Pregunta (naranja = pregunta inversa, ya venía invertida)"); ax.set_ylabel("Promedio (1 a 6)")
guardar_fig(fig, "09_preguntas.png")

# 9.10 covarianza y correlación
fig, axs = plt.subplots(1, 2, figsize=(8, 3.5))
for ax, M, titulo, cmap in ((axs[0], covarianza, "Covarianza", "Blues"), (axs[1], correlacion, "Correlación (Pearson)", "RdBu_r")):
    datos = M.values if titulo.startswith("Corr") else np.sign(M.values) * np.log10(1 + abs(M.values))
    ax.imshow(datos, cmap=cmap, vmin=-1 if titulo.startswith("Corr") else None, vmax=1 if titulo.startswith("Corr") else None)
    ax.set_xticks(range(3), M.columns); ax.set_yticks(range(3), M.index); ax.set_title(titulo)
    for i in range(3):
        for j in range(3):
            v = M.iloc[i, j]
            oscuro = abs(v) > (5 if titulo == "Covarianza" else 0.6)
            ax.text(j, i, f"{v:.2f}", ha="center", va="center", color="white" if oscuro else "#1b1b1b")
guardar_fig(fig, "10_covarianza_correlacion.png")

# ---------------------------------------------------------------- 10. resumen en pantalla
g = resumen["grupo"]
print(f"Personas: {n}")
print(f"Felicidad promedio del grupo: {g['media']:.2f} de 6 ({nivel(round(g['media'], 2))})")
print(f"Mediana {g['mediana']:.2f} | desviación estándar {g['desviacion_estandar']:.2f} | varianza {g['varianza']:.2f}")
print(f"Comparado con una persona promedio (4): p = {resumen['comparado_con_4.0']['p']:.3f}")
print(f"Alfa de Cronbach: {alfa:.2f} | diferencia mínima entre personas: {diferencia_minima:.2f}")
print("\nNiveles:\n", tabla_niveles[tabla_niveles["personas"] > 0].to_string())
print("\nComparación por grupos:\n", tabla_grupos[["variable", "media_a", "media_b", "diferencia", "p_welch"]].round(3).to_string(index=False))
print(f"\nResultados guardados en la carpeta '{SALIDA}/'")
