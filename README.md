# Análisis de producción — Vaca Muerta 🛢️

Análisis de la producción de petróleo y gas de la formación **Vaca Muerta**
(Cuenca Neuquina, Argentina) a partir de **datos abiertos oficiales** de la
Secretaría de Energía de la Nación: **213.000+ registros mensuales de 3.300+ pozos**
no convencionales, descargados de forma reproducible vía API.

**Stack:** Python · Pandas · Matplotlib · API REST (CKAN)

---

## Qué encontré

- La producción de petróleo llegó a 29,1 millones de m³ en 2025, casi 6 veces
  lo que se producía en 2019. Vaca Muerta dejó de ser una promesa hace rato.
- En 2025 hubo 2.694 pozos con producción efectiva, y el ritmo de actividad
  viene acelerando año a año desde 2020.
- YPF produce casi 4 veces más petróleo que Vista Energy, su seguidor inmediato
  (15,7 M m³ en 2025). Aun así, el top 10 muestra bastante competencia entre
  operadoras locales e internacionales.
- La curva tipo se comporta como se espera en un pozo shale: pico de producción
  en los primeros 2-3 meses y una caída de ~60% en el primer año. Lo interesante
  es que las cohortes más nuevas arrancan con picos más altos, señal de mejoras
  en la completación y ramas laterales más largas.
- El caudal está calculado sobre los días que el pozo efectivamente fluyó, no
  sobre el mes completo. Suena a detalle, pero cambia el primer mes de la curva
  en un 60% (ver notas metodológicas).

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
python src/download_data.py

# 2. Generar las figuras
python src/analysis.py
```

## Estructura

```
├── src/
│   ├── download_data.py       # descarga reproducible vía API CKAN (paginada, con reintentos)
│   └── analysis.py            # limpieza, agregaciones y visualizaciones
├── figures/                 # gráficos generados (PNG)
├── data/                    # datos crudos (no versionados)
└── requirements.txt
```

## Notas metodológicas

- Los totales anuales excluyen el año en curso (datos parciales).
- La curva tipo promedia el caudal diario de pozos petrolíferos, alineados por
  meses desde su primer mes con producción.
- El caudal se calcula sobre el **TEF** (tiempo efectivo de flujo), que indica
  cuántos días del mes el pozo realmente produjo, y no sobre los 30,4 días del
  mes. La diferencia es decisiva en el primer mes: los pozos arrancan a mitad de
  mes (TEF medio de 15,9 días contra 29,2 en el mes 6), así que dividir por el
  mes completo subestimaba el caudal inicial un 60% y generaba un "arranque
  suave" que no era real. Del mes 1 en adelante la corrección es del 2 al 7%.

---

**Clemente Cifuentes** — Data Analyst ·
[LinkedIn](https://www.linkedin.com/in/clemente-cifuentes/) ·
[Portafolio](https://github.com/clementecifuentes)
