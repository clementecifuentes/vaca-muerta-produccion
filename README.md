# Análisis de producción — Vaca Muerta 🛢️

Análisis de la producción de petróleo y gas de la formación **Vaca Muerta**
(Cuenca Neuquina, Argentina) a partir de **datos abiertos oficiales** de la
Secretaría de Energía de la Nación: **213.000+ registros mensuales de 3.300+ pozos**
no convencionales, descargados de forma reproducible vía API.

**Stack:** Python · Pandas · Matplotlib · API REST (CKAN)

---

## Hallazgos principales

- La producción de petróleo alcanzó **29,1 millones de m³ en 2025**, casi 6 veces
  el nivel de 2019 — Vaca Muerta pasó de proyecto piloto a motor del sector
  energético argentino.
- **2.694 pozos** registraron producción efectiva en 2025, con la actividad
  acelerándose año a año desde 2020.
- **YPF lidera con amplia ventaja** (15,7 M m³ de petróleo en 2025, casi 4 veces
  su seguidor Vista Energy), pero el top 10 muestra un ecosistema competitivo de
  operadoras locales e internacionales.
- La **curva tipo** confirma el comportamiento clásico del shale: pico de
  producción en los primeros 2-3 meses y declinación de ~60% en el primer año.
  Las cohortes recientes muestran picos iniciales más altos — reflejo de mejoras
  en completación y ramas laterales más largas.

## Visualizaciones

### Evolución de la producción
![Producción anual de petróleo y gas](figures/01_produccion_anual.png)

### Ranking de operadoras
![Top 10 operadoras por producción de petróleo](figures/02_top_empresas.png)

### Actividad en la cuenca
![Pozos con producción efectiva por año](figures/03_pozos_activos.png)

### Declinación de pozos shale
![Curva tipo por cohorte de inicio](figures/04_curvas_tipo.png)

## Fuente de datos

[Producción de petróleo y gas por pozo (Capítulo IV)](http://datos.energia.gob.ar/dataset/produccion-de-petroleo-y-gas-por-pozo)
— Secretaría de Energía, República Argentina. Datos públicos actualizados
mensualmente, filtrados por formación `vaca muerta` (recurso no convencional).

## Reproducir el análisis

```bash
pip install -r requirements.txt

# 1. Descargar los datos (≈213 mil filas, ~40 MB)
python src/descargar_datos.py

# 2. Generar las figuras
python src/analisis.py
```

## Estructura

```
├── src/
│   ├── descargar_datos.py   # descarga reproducible vía API CKAN (paginada, con reintentos)
│   └── analisis.py          # limpieza, agregaciones y visualizaciones
├── figures/                 # gráficos generados (PNG)
├── data/                    # datos crudos (no versionados)
└── requirements.txt
```

## Notas metodológicas

- Los totales anuales excluyen el año en curso (datos parciales).
- La curva tipo promedia el caudal diario aproximado (`prod_pet / 30,4`) de pozos
  petrolíferos, alineados por meses desde su primer mes con producción.
- `tef` (tiempo efectivo de flujo) está disponible en el dataset para refinar el
  caudal por días reales de operación — extensión pendiente.

---

**Clemente Cifuentes** — Data Analyst ·
[LinkedIn](https://linkedin.com/in/clementecifuentes) ·
[Portafolio](https://github.com/clementecifuentes)
