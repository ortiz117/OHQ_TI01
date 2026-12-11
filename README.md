# ¿Qué tan feliz es el grupo TI701?

Proyecto de **Taller de Investigación 1** del Instituto Tecnológico Superior de Salvatierra (ITESS), Ingeniería en Tecnologías de la Información y Comunicaciones.

**Autor:** Isaac Ortiz Arias (TI23110372)
**Docente:** Dr. Francisco Javier Montecillos Puente
**Fecha:** diciembre de 2026

## De qué se trata

Quise saber qué tan feliz es mi grupo y poder comparar la felicidad entre compañeros. Para eso, 24 compañeros del grupo TI701 contestaron el **Oxford Happiness Questionnaire** (Hills y Argyle, 2002): 29 frases que se contestan del 1 (nada de acuerdo) al 6 (muy de acuerdo).

El puntaje de cada persona es el promedio de sus respuestas. Las 12 preguntas escritas "al revés" (1, 5, 6, 10, 13, 14, 19, 23, 24, 27, 28 y 29) ya venían invertidas por mis compañeros al contestar, así que el programa no las vuelve a invertir.

## Archivos

```
felicidad-ti701/
├── analisis_ohq.py                 programa que hace todo el análisis
├── requirements.txt                librerías que necesita
├── datos/
│   └── ohq_resultados_limpio.csv   respuestas limpias (sin nombres)
└── resultados/                     lo que genera el programa
    ├── resumen.json                todos los números importantes
    ├── tablas/                     tablas en CSV
    └── figuras/                    gráficas en PNG
```

En el CSV cada persona aparece con una clave (P01 a P24) en lugar de su nombre, para proteger la privacidad de mis compañeros.

| Columna | Qué es |
|---|---|
| `id_participante` | Clave de la persona (P01 a P24) |
| `genero`, `edad`, `trabaja`, `beca` | Datos generales |
| `promedio_general` | Promedio de calificaciones (falta en una persona) |
| `item_01` … `item_29` | Respuesta a cada pregunta (1 a 6); vacío si no es válida |
| `items_validos` | Cuántas preguntas contestó bien |
| `felicidad_media` | Puntaje de felicidad (promedio de sus respuestas) |

## Cómo correrlo

Necesitas Python 3.9 o más reciente.

```bash
pip install -r requirements.txt
python analisis_ohq.py
```

El programa imprime un resumen en pantalla y vuelve a generar todo lo que está en `resultados/`. También puedes pasarle otro archivo con las mismas columnas:

```bash
python analisis_ohq.py otro_archivo.csv
```

## Qué calcula

- Promedio, mediana, varianza, desviación estándar e intervalo de confianza del grupo.
- Si el grupo es distinto de una persona promedio (4) con una prueba t.
- Cuántas personas hay en cada nivel de felicidad.
- Qué tan confiable fue el test (alfa de Cronbach) y la diferencia mínima para decir que una persona es más feliz que otra.
- Comparaciones por género, trabajo y beca (t de Welch, U de Mann-Whitney y g de Hedges).
- Covarianza y correlación de la felicidad con el promedio de calificaciones y la edad.
- El promedio de cada pregunta.

## Resultados principales

| Dato | Valor |
|---|---|
| Felicidad promedio del grupo | **3.76 de 6** ("ni feliz ni infeliz") |
| Mediana | 3.90 |
| Desviación estándar | 0.64 |
| Comparado con una persona promedio (4) | p = .076, la diferencia puede ser casualidad |
| Confiabilidad del test (alfa) | .90 |
| Diferencia mínima entre dos personas | 0.57 puntos |
| Correlación con el promedio de calificaciones | 0.20 (débil) |
| Correlación con la edad | 0.03 (casi nada) |

Por género, trabajo y beca no hubo diferencias claras. La más grande fue la de la beca: 3.87 con beca contra 3.48 sin beca (p = .194).

![Cómo se reparte la felicidad en el grupo](resultados/figuras/01_distribucion.png)

![Felicidad según si tienen beca o no](resultados/figuras/05_beca.png)

![Covarianza y correlación](resultados/figuras/10_covarianza_correlacion.png)

## Referencias

- Hills, P., & Argyle, M. (2002). The Oxford Happiness Questionnaire: A compact scale for the measurement of psychological well-being. *Personality and Individual Differences, 33*(7), 1073–1082. https://doi.org/10.1016/S0191-8869(01)00213-6
- Cronbach, L. J. (1951). Coefficient alpha and the internal structure of tests. *Psychometrika, 16*(3), 297–334.
- Welch, B. L. (1947). The generalization of "Student's" problem when several different population variances are involved. *Biometrika, 34*(1–2), 28–35.
- McKinney, W. (2010). Data structures for statistical computing in Python. *Proceedings of the 9th Python in Science Conference*, 56–61.
- Virtanen, P., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272.
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95.
