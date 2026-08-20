"""
Production analysis for the Vaca Muerta shale formation (Neuquen Basin).

Builds the figures referenced by the README from data/vaca_muerta.csv
(see src/download_data.py to obtain the data).

Usage:
    python src/analysis.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd

SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"
BLUE = "#2a78d6"
ORANGE = "#eb6834"
AQUA = "#1baf7a"

DAYS_PER_MONTH = 30.4
COHORTS = [2019, 2021, 2023]
COHORT_COLORS = [AQUA, ORANGE, BLUE]
MAX_MONTHS = 36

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


def load_data(path: str = "data/vaca_muerta.csv") -> pd.DataFrame:
    """Load the raw export; one row is one well in one month."""
    df = pd.read_csv(path, dtype={"anio": "Int64", "mes": "Int64"})
    df["fecha"] = pd.to_datetime(df["fecha_data"], errors="coerce")
    return df


def last_complete_year(df: pd.DataFrame) -> int:
    """Latest calendar year with all twelve months reported."""
    last_month = df.groupby("anio")["mes"].max()
    return int(last_month[last_month == 12].index.max())


def plot_annual_production(df: pd.DataFrame, last_year: int) -> None:
    """
    Oil and gas totals per year, on separate panels.

    The two series use different units (oil in m3, gas in thousands of m3),
    so they get one axis each instead of being forced onto a shared scale.
    """
    annual = (
        df[df["anio"] <= last_year]
        .groupby("anio")[["prod_pet", "prod_gas"]]
        .sum()
    )
    oil = annual["prod_pet"] / 1e6
    gas = annual["prod_gas"] / 1e6

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    fig.suptitle("Producción anual de Vaca Muerta", fontweight="bold",
                 fontsize=14, x=0.02, ha="left")

    panels = (
        (ax1, oil, BLUE, "Petróleo", "millones de m³"),
        (ax2, gas, ORANGE, "Gas natural", "miles de millones de m³"),
    )
    for ax, series, color, title, unit in panels:
        ax.plot(series.index.astype(int), series.values, color=color,
                linewidth=2, marker="o", markersize=5)
        ax.set_title(title, loc="left")
        ax.set_ylabel(unit)
        ax.set_ylim(bottom=0)
        ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
        ax.annotate(f"{series.values[-1]:,.1f}",
                    (int(series.index[-1]), series.values[-1]),
                    textcoords="offset points", xytext=(0, 9), ha="center",
                    fontsize=9, fontweight="bold", color=INK)

    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig("figures/01_produccion_anual.png", bbox_inches="tight")
    plt.close(fig)


def plot_top_operators(df: pd.DataFrame, last_year: int) -> None:
    """Ten largest operators by oil production in the last complete year."""
    top = (
        df[df["anio"] == last_year]
        .groupby("empresa")["prod_pet"].sum()
        .div(1e6)
        .sort_values()
        .tail(10)
    )
    labels = (
        top.index.str.replace(r"\s*S\.?(A|R)\.?L?\.?U?\.?$", "", regex=True)
        .str.replace("ARGENTINA", "ARG.", regex=False)
        .str.title()
        .str.replace("Ypf", "YPF", regex=False)
        .str.replace(r"\s+Sl$", "", regex=True)
    )

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(labels, top.values, color=BLUE, height=0.62)
    ax.set_title(
        f"Top 10 operadoras por producción de petróleo — {last_year}",
        loc="left", pad=14,
    )
    ax.set_xlabel("millones de m³")
    ax.grid(axis="y", visible=False)
    for bar, value in zip(bars, top.values):
        ax.annotate(f"{value:,.1f}",
                    (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    textcoords="offset points", xytext=(5, 0),
                    va="center", fontsize=9, color=INK_2)

    fig.tight_layout()
    fig.savefig("figures/02_top_empresas.png", bbox_inches="tight")
    plt.close(fig)


def plot_active_wells(df: pd.DataFrame, last_year: int) -> None:
    """
    Wells that actually produced each year.

    Wells under study, shut in or abandoned report zero volume and are
    excluded, so the curve tracks real activity rather than registrations.
    """
    active = (
        df[(df["anio"] <= last_year)
           & ((df["prod_pet"] > 0) | (df["prod_gas"] > 0))]
        .groupby("anio")["idpozo"].nunique()
    )

    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(active.index.astype(int), active.values, color=BLUE,
            linewidth=2, marker="o", markersize=5)
    ax.set_title("Pozos con producción efectiva por año", loc="left", pad=12)
    ax.set_ylabel("pozos")
    ax.set_ylim(bottom=0)
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    ax.annotate(f"{active.values[-1]:,}",
                (int(active.index[-1]), active.values[-1]),
                textcoords="offset points", xytext=(0, 9), ha="center",
                fontsize=9, fontweight="bold", color=INK)

    fig.tight_layout()
    fig.savefig("figures/03_pozos_activos.png", bbox_inches="tight")
    plt.close(fig)


def plot_type_curves(df: pd.DataFrame) -> None:
    """
    Average oil rate per well against months since first production,
    split by the year each well came online.

    Rate is divided by TEF, the days the well actually flowed, instead of a
    fixed month. Wells come online mid month, so the fixed divisor understated
    the first month by about 60 percent and produced a ramp up that does not
    exist; from month one onward the correction is 2 to 7 percent.
    """
    oil = df[(df["tipopozo"] == "Petrolífero") & (df["prod_pet"] > 0)].copy()
    oil["period"] = oil["anio"] * 12 + oil["mes"]

    first_month = oil.groupby("idpozo")["period"].min().rename("start")
    oil = oil.join(first_month, on="idpozo")
    oil["months_online"] = oil["period"] - oil["start"]
    oil["cohort"] = (oil["start"] - 1) // 12

    flow_days = oil["tef"].where(oil["tef"] > 0, DAYS_PER_MONTH)
    oil["rate"] = oil["prod_pet"] / flow_days

    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    for year, color in zip(COHORTS, COHORT_COLORS):
        group = oil[(oil["cohort"] == year)
                    & (oil["months_online"] <= MAX_MONTHS)]
        curve = group.groupby("months_online")["rate"].mean()
        wells = group["idpozo"].nunique()
        ax.plot(curve.index, curve.values, color=color, linewidth=2,
                label=f"Pozos iniciados en {year} (n={wells:,})")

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
    Path("figures").mkdir(exist_ok=True)
    df = load_data()
    last_year = last_complete_year(df)

    print(f"Records: {len(df):,} | Wells: {df['idpozo'].nunique():,} | "
          f"Last complete year: {last_year}")

    plot_annual_production(df, last_year)
    plot_top_operators(df, last_year)
    plot_active_wells(df, last_year)
    plot_type_curves(df)
    print("Figures written to figures/")


if __name__ == "__main__":
    main()
