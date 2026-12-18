
from pathlib import Path
import pandas as pd
import numpy as np

# --------------------------------------------------
# 1. CONFIGURACIÓN Y CARGA
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

df = pd.read_csv(DATA / "hotel_bookings_modified.csv")

print("=" * 65)
print("HOTEL BOOKING - ANÁLISIS EXPLORATORIO")
print("=" * 65)

print(f"\nReservas analizadas: {len(df):,}")
print(f"Variables disponibles: {len(df.columns)}")


# --------------------------------------------------
# 2. HALLAZGO 1: ORIGEN Y CANCELACIONES
# --------------------------------------------------

print("\n\n1. CANCELACIONES SEGÚN EL ORIGEN")

# Excluir países desconocidos de la comparación principal
df_origin = df[df["country"].notna()].copy()

df_origin["origin"] = np.where(
    df_origin["country"] == "PRT",
    "Residentes portugueses",
    "Clientes internacionales"
)

origin_summary = (
    df_origin.groupby("origin")
    .agg(
        reservas=("is_canceled", "size"),
        cancelaciones=("is_canceled", "sum"),
        tasa_cancelacion=("is_canceled", "mean")
    )
    .reset_index()
)

origin_summary["tasa_cancelacion"] *= 100

print(origin_summary.to_string(index=False))

# Diferencia entre tasas
rates = origin_summary.set_index("origin")["tasa_cancelacion"]

difference_origin = (
    rates["Residentes portugueses"]
    - rates["Clientes internacionales"]
)

print(f"\nDiferencia: {difference_origin:.2f} puntos porcentuales")


# --------------------------------------------------
# 3. HALLAZGO 2: TIPO DE HOTEL Y CANCELACIONES
# --------------------------------------------------

print("\n\n2. CANCELACIONES SEGÚN EL TIPO DE HOTEL")

hotel_summary = (
    df.groupby("hotel")
    .agg(
        reservas=("is_canceled", "size"),
        cancelaciones=("is_canceled", "sum"),
        tasa_cancelacion=("is_canceled", "mean"),
        ADR_mediano=("adr", "median"),
        ADR_medio=("adr", "mean")
    )
    .reset_index()
)

hotel_summary["tasa_cancelacion"] *= 100

print(hotel_summary.to_string(index=False))

hotel_rates = hotel_summary.set_index("hotel")["tasa_cancelacion"]

difference_hotel = (
    hotel_rates["City Hotel"]
    - hotel_rates["Resort Hotel"]
)

print(f"\nDiferencia: {difference_hotel:.2f} puntos porcentuales")


# --------------------------------------------------
# 4. EVOLUCIÓN TEMPORAL COMPLEMENTARIA
# --------------------------------------------------

print("\n\n3. EVOLUCIÓN TEMPORAL")

temporal = (
    df.groupby(["arrival_date_year", "hotel"])
    .agg(
        reservas=("is_canceled", "size"),
        cancelaciones=("is_canceled", "sum"),
        tasa_cancelacion=("is_canceled", "mean")
    )
    .reset_index()
)

temporal["tasa_cancelacion"] *= 100

print(temporal.to_string(index=False))


# --------------------------------------------------
# 5. COMPROBACIÓN DE VALORES DESCONOCIDOS
# --------------------------------------------------

print("\n\n4. PAÍSES SIN IDENTIFICAR")

unknown = df["country"].isna().sum()

print(f"Reservas sin país identificado: {unknown:,}")
print(f"Porcentaje: {unknown / len(df) * 100:.2f}%")


print("\n\nANÁLISIS COMPLETADO")


# 6. CANCELACIONES SEGÚN ORIGEN Y TIPO DE HOTEL

print("\n5. CANCELACIONES SEGÚN ORIGEN Y TIPO DE HOTEL")

df_cruce = df[df["country"].notna()].copy()

df_cruce["origin"] = np.where(
    df_cruce["country"] == "PRT",
    "Residentes portugueses",
    "Clientes internacionales"
)

cruce = (
    df_cruce
    .groupby(["hotel", "origin"])
    .agg(
        reservas=("is_canceled", "size"),
        cancelaciones=("is_canceled", "sum"),
        tasa_cancelacion=("is_canceled", "mean")
    )
    .reset_index()
)

cruce["tasa_cancelacion"] *= 100

print(cruce.to_string(index=False))

