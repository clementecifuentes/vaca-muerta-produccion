"""
Análisis de la producción de la formación Vaca Muerta (shale, Cuenca Neuquina).

Genera las figuras del README a partir de data/vaca_muerta.csv
(ver src/descargar_datos.py para obtener los datos).

Uso:
    python src/analisis.py
"""

import sys

# La consola de Windows usa cp1252 y rompe con acentos y flechas
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

# ── Estilo (paleta validada para accesibilidad) ──────────────────────────────
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"
BLUE = "#2a78d6"      # slot 1 — petróleo
ORANGE = "#eb6834"    # slot 2 — gas
AQUA = "#1baf7a"      # slot 3

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "font.family": "Segoe UI",
    "text.color": INK,
    "axes.edgecolor": BASELINE,
    "axes.labelcolor": INK_2,
    "axes.titlecolor": INK,
    "axes.titleweight": "bold",
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.axisbelow": True,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "figure.dpi": 150,
})


def cargar_datos(ruta: str = "data/vaca_muerta.csv") -> pd.DataFrame:
    df = pd.read_csv(ruta, dtype={"anio": "Int64", "mes": "Int64"})
    df["fecha"] = pd.to_datetime(df["fecha_data"], errors="coerce")
    # Nos quedamos con registros con producción u operación reales
    return df


def fig_produccion_anual(df: pd.DataFrame, ultimo_anio_completo: int) -> None:
    """Panel doble: producción anual de petróleo y de gas (un eje por medida)."""
    anual = (
        df[df["anio"] <= ultimo_anio_completo]
        .groupby("anio")[["prod_pet", "prod_gas"]]
        .sum()
    )
    pet = anual["prod_pet"] / 1e6            # m³ → millones de m³
    gas = anual["prod_gas"] / 1e6            # miles de m³ → miles de millones de m³

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    fig.suptitle("Producción anual de Vaca Muerta", fontweight="bold",
                 fontsize=14, x=0.02, ha="left")

    for ax, serie, color, titulo, unidad in (
        (ax1, pet, BLUE, "Petróleo", "millones de m³"),
        (ax2, gas, ORANGE, "Gas natural", "miles de millones de m³"),
    ):
        ax.plot(serie.index.astype(int), serie.values, color=color, linewidth=2,
                marker="o", markersize=5)
        ax.set_title(titulo, loc="left")
        ax.set_ylabel(unidad)
        ax.set_ylim(bottom=0)
        ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
        # Etiqueta directa solo en el último punto
        ult_x, ult_y = int(serie.index[-1]), serie.values[-1]
        ax.annotate(f"{ult_y:,.1f}", (ult_x, ult_y), textcoords="offset points",
                    xytext=(0, 9), ha="center", fontsize=9,
                    fontweight="bold", color=INK)

    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig("figures/01_produccion_anual.png", bbox_inches="tight")
    plt.close(fig)


def fig_top_empresas(df: pd.DataFrame, ultimo_anio_completo: int) -> None:
    """Top 10 operadoras por producción de petróleo en el último año completo."""
    top = (
        df[df["anio"] == ultimo_anio_completo]
        .groupby("empresa")["prod_pet"].sum()
        .div(1e6)
        .sort_values()
        .tail(10)
    )
    # Nombres cortos para el eje
    etiquetas = (
        top.index.str.replace(r"\s*S\.?(A|R)\.?L?\.?U?\.?$", "", regex=True)
        .str.replace("ARGENTINA", "ARG.", regex=False)
        .str.title()
        .str.replace("Ypf", "YPF", regex=False)
        .str.replace(r"\s+Sl$", "", regex=True)
    )

    fig, ax = plt.subplots(figsize=(9, 5))
    barras = ax.barh(etiquetas, top.values, color=BLUE, height=0.62)
    ax.set_title(
        f"Top 10 operadoras por producción de petróleo — {ultimo_anio_completo}",
        loc="left", pad=14,
    )
    ax.set_xlabel("millones de m³")
    ax.grid(axis="y", visible=False)
    for barra, valor in zip(barras, top.values):
        ax.annotate(f"{valor:,.1f}",
                    (barra.get_width(), barra.get_y() + barra.get_height() / 2),
                    textcoords="offset points", xytext=(5, 0),
                    va="center", fontsize=9, color=INK_2)

    fig.tight_layout()
    fig.savefig("figures/02_top_empresas.png", bbox_inches="tight")
    plt.close(fig)


def fig_pozos_activos(df: pd.DataFrame, ultimo_anio_completo: int) -> None:
    """Cantidad de pozos con producción efectiva por año."""
    activos = (
        df[(df["anio"] <= ultimo_anio_completo)
           & ((df["prod_pet"] > 0) | (df["prod_gas"] > 0))]
        .groupby("anio")["idpozo"].nunique()
    )

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(activos.index.astype(int), activos.values, color=BLUE,
            linewidth=2, marker="o", markersize=5)
    ax.set_title("Pozos con producción efectiva por año", loc="left", pad=12)
    ax.set_ylabel("pozos")
    ax.set_ylim(bottom=0)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ult_x, ult_y = int(activos.index[-1]), activos.values[-1]
    ax.annotate(f"{ult_y:,}", (ult_x, ult_y), textcoords="offset points",
                xytext=(0, 9), ha="center", fontsize=9,
                fontweight="bold", color=INK)

    fig.tight_layout()
    fig.savefig("figures/03_pozos_activos.png", bbox_inches="tight")
    plt.close(fig)


def fig_curvas_tipo(df: pd.DataFrame) -> None:
    """
    Curva de producción promedio por pozo según meses en producción,
    comparando cohortes de entrada (año del primer mes con producción).
    Refleja la declinación típica de un pozo shale.
    """
    oil = df[(df["tipopozo"] == "Petrolífero") & (df["prod_pet"] > 0)].copy()
    oil["periodo"] = oil["anio"] * 12 + oil["mes"]

    primer_mes = oil.groupby("idpozo")["periodo"].min().rename("inicio")
    oil = oil.join(primer_mes, on="idpozo")
    oil["mes_en_prod"] = oil["periodo"] - oil["inicio"]
    oil["anio_inicio"] = ((oil["inicio"] - 1) // 12)

    # Caudal diario sobre los días que el pozo realmente fluyó (TEF).
    # Usar 30,4 días fijos subestima un 60% el primer mes, porque los pozos
    # arrancan a mitad de mes (TEF medio de 15,9 días contra 29,2 en el mes 6).
    dias = oil["tef"].where(oil["tef"] > 0, 30.4)
    oil["caudal"] = oil["prod_pet"] / dias

    cohortes = [2019, 2021, 2023]
    colores = [AQUA, ORANGE, BLUE]

    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    for anio, color in zip(cohortes, colores):
        grupo = oil[(oil["anio_inicio"] == anio) & (oil["mes_en_prod"] <= 36)]
        curva = grupo.groupby("mes_en_prod")["caudal"].mean()
        n = grupo["idpozo"].nunique()
        ax.plot(curva.index, curva.values, color=color, linewidth=2,
                label=f"Pozos iniciados en {anio} (n={n:,})")

    ax.set_title("Curva tipo: producción promedio de petróleo por pozo",
                 loc="left", pad=12)
    ax.set_xlabel("meses desde el inicio de producción")
    ax.set_ylabel("m³ / día por pozo")
    ax.set_ylim(bottom=0)
    ax.legend(frameon=False, fontsize=9, labelcolor=INK_2)

    fig.tight_layout()
    fig.savefig("figures/04_curvas_tipo.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    df = cargar_datos()

    # Último año calendario completo presente en los datos
    ultimo_mes = df.groupby("anio")["mes"].max()
    completos = ultimo_mes[ultimo_mes == 12].index
    ultimo_anio_completo = int(completos.max())

    print(f"Registros: {len(df):,} | Pozos: {df['idpozo'].nunique():,} | "
          f"Último año completo: {ultimo_anio_completo}")

    fig_produccion_anual(df, ultimo_anio_completo)
    fig_top_empresas(df, ultimo_anio_completo)
    fig_pozos_activos(df, ultimo_anio_completo)
    fig_curvas_tipo(df)
    print("Figuras generadas en figures/")


if __name__ == "__main__":
    main()
