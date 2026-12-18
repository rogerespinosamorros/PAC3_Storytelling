
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --------------------------------------------------
# 1. CARGA DE DATOS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"

OUTPUTS.mkdir(exist_ok=True)

df = pd.read_csv(DATA / "hotel_bookings_modified.csv")

# --------------------------------------------------
# 2. PREPARACIÓN DE LOS DATOS
# --------------------------------------------------

df_origin = df[df["country"].notna()].copy()

df_origin["origin"] = df_origin["country"].apply(
    lambda country: "Clients amb origen a Portugal"
    if country == "PRT"
    else "Clients amb origen internacional"
)

resumen = (
    df_origin.groupby("origin")
    .agg(
        reservas=("is_canceled", "size"),
        tasa_cancelacion=("is_canceled", "mean")
    )
    .reset_index()
)

resumen["tasa_cancelacion"] *= 100

# Orden de presentación
orden = [
    "Clients amb origen a Portugal",
    "Clients amb origen internacional"
]

resumen["origin"] = pd.Categorical(
    resumen["origin"],
    categories=orden,
    ordered=True
)

resumen = resumen.sort_values("origin")

# --------------------------------------------------
# 3. DISEÑO DEL GRÁFICO
# --------------------------------------------------

sns.set_theme(style="whitegrid")

fig, ax = plt.subplots(figsize=(10, 6))

sns.barplot(
    data=resumen,
    x="origin",
    y="tasa_cancelacion",
    hue="origin",
    palette=["#D97757", "#527C91"],
    legend=False,
    ax=ax
)

# Etiquetas de porcentaje y volumen
for i, fila in resumen.reset_index(drop=True).iterrows():
    ax.text(
        i,
        fila["tasa_cancelacion"] + 1,
        f'{fila["tasa_cancelacion"]:.1f}%',
        ha="center",
        fontsize=13,
        fontweight="bold"
    )

    ax.text(
        i,
        3,
        f'{fila["reservas"]:,} reservas'.replace(",", "."),
        ha="center",
        fontsize=10
    )

ax.set_title(
    "L'origen del client està associat a diferències\n"
    "importants en les cancel·lacions",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("")
ax.set_ylabel("Reserves cancelades (%)", fontsize=11)

ax.set_ylim(0, 70)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)

plt.tight_layout()

fig.savefig(
    OUTPUTS / "01_cancelaciones_origen.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()



# --------------------------------------------------
# 5. SEGUNDO GRÁFICO: GRÀFIC DE PUNTS CONNECTATS
# --------------------------------------------------

df_cruce = df[df["country"].notna()].copy()

df_cruce["origin"] = df_cruce["country"].apply(
    lambda country: "Clients amb origen a Portugal"
    if country == "PRT"
    else "Clients amb origen internacional"
)

cruce = (
    df_cruce.groupby(["hotel", "origin"])
    .agg(
        reservas=("is_canceled", "size"),
        tasa_cancelacion=("is_canceled", "mean")
    )
    .reset_index()
)

cruce["tasa_cancelacion"] *= 100

# Orden de presentación
orden_hoteles = ["City Hotel", "Resort Hotel"]

# Colores coherentes con el primer gráfico
colores = {
    "Clients amb origen a Portugal": "#D97757",
    "Clients amb origen internacional": "#527C91"
}

# Posiciones verticales
posiciones = {
    "City Hotel": 1,
    "Resort Hotel": 0
}

fig, ax = plt.subplots(figsize=(11, 6))

# Dibujar cada pareja de puntos
for hotel in orden_hoteles:

    grupo = cruce[cruce["hotel"] == hotel]

    portugal = grupo[
        grupo["origin"] == "Clients amb origen a Portugal"
    ].iloc[0]

    internacional = grupo[
        grupo["origin"] == "Clients amb origen internacional"
    ].iloc[0]

    y = posiciones[hotel]

    # Línea que conecta los dos valores
    ax.plot(
        [internacional["tasa_cancelacion"],
         portugal["tasa_cancelacion"]],
        [y, y],
        color="#C9C9C9",
        linewidth=3,
        zorder=1
    )

    # Puntos
    ax.scatter(
        portugal["tasa_cancelacion"],
        y,
        s=180,
        color=colores["Clients amb origen a Portugal"],
        zorder=3,
        label="Clients amb origen a Portugal" if hotel == "City Hotel" else ""
    )

    ax.scatter(
        internacional["tasa_cancelacion"],
        y,
        s=180,
        color=colores["Clients amb origen internacional"],
        zorder=3,
        label="Clients amb origen internacional" if hotel == "City Hotel" else ""
    )

    # Porcentajes
    ax.text(
        portugal["tasa_cancelacion"] + 2,
        y,
        f'{portugal["tasa_cancelacion"]:.1f}%',
        va="center",
        fontsize=11,
        fontweight="bold"
    )

    ax.text(
        internacional["tasa_cancelacion"] - 2,
        y,
        f'{internacional["tasa_cancelacion"]:.1f}%',
        va="center",
        ha="right",
        fontsize=11,
        fontweight="bold"
    )

# Ejes y títulos en catalán
ax.set_yticks([1, 0])
ax.set_yticklabels(["Hotel urbà", "Hotel vacacional"])

ax.set_title(
    "La diferència per origen es manté\n"
    "en tots dos tipus d'hotel",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Taxa de cancel·lació (%)", fontsize=11)
ax.set_ylabel("")

ax.set_xlim(0, 80)
ax.set_ylim(-0.6, 1.6)

ax.legend(
    title="Origen del client",
    frameon=False,
    loc="upper right"
)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)

ax.grid(axis="y", visible=False)
ax.grid(axis="x", alpha=0.25)

plt.tight_layout()

fig.savefig(
    OUTPUTS / "02_cancelaciones_origen_hotel.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()


# --------------------------------------------------
# 5. TERCER GRÁFICO: CANCELACIONES SEGÚN TIPO DE HOTEL
# --------------------------------------------------

hotel_resumen = (
    df.groupby("hotel")
    .agg(
        reservas=("is_canceled", "size"),
        cancelaciones=("is_canceled", "sum"),
        tasa_cancelacion=("is_canceled", "mean")
    )
    .reset_index()
)

hotel_resumen["tasa_cancelacion"] *= 100

# Traducción de categorías para la visualización
nombres_hoteles = {
    "City Hotel": "Hotel de ciutat",
    "Resort Hotel": "Hotel de vacances"
}

hotel_resumen["hotel_catala"] = (
    hotel_resumen["hotel"].map(nombres_hoteles)
)

# Ordenar de mayor a menor tasa
hotel_resumen = hotel_resumen.sort_values(
    "tasa_cancelacion",
    ascending=True
)

# Diseño
fig, ax = plt.subplots(figsize=(10, 5))

colores = ["#527C91", "#D97757"]

barras = ax.barh(
    hotel_resumen["hotel_catala"],
    hotel_resumen["tasa_cancelacion"],
    color=colores,
    height=0.5
)

# Etiquetas de porcentaje y volumen
for barra, (_, fila) in zip(barras, hotel_resumen.iterrows()):

    ax.text(
        barra.get_width() + 1,
        barra.get_y() + barra.get_height() / 2,
        f'{fila["tasa_cancelacion"]:.1f}%',
        va="center",
        fontsize=12,
        fontweight="bold"
    )

    ax.text(
        1,
        barra.get_y() + barra.get_height() / 2,
        f'{fila["reservas"]:,} reserves'.replace(",", "."),
        va="center",
        fontsize=9,
        color="white",
        fontweight="bold"
    )

ax.set_title(
    "Les cancel·lacions són més freqüents\n"
    "als hotels de ciutat",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Taxa de cancel·lació (%)", fontsize=11)
ax.set_ylabel("")

ax.set_xlim(0, 55)

ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.spines["left"].set_visible(False)

ax.grid(axis="y", visible=False)
ax.grid(axis="x", alpha=0.25)

plt.tight_layout()

fig.savefig(
    OUTPUTS / "03_cancelaciones_tipo_hotel.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
