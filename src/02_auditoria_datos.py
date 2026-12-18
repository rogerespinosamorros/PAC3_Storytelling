
from pathlib import Path
import pandas as pd

# Rutas del proyecto
ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# Cargar dataset original
df = pd.read_csv(DATA / "hotel_bookings.csv")

print("=" * 55)
print("AUDITORÍA DE LIMPIEZA DE DATOS")
print("=" * 55)

print(f"\nRegistros originales: {len(df):,}")

# 1. Adultos: menos de 5
df = df[df["adults"] < 5].copy()
print(f"Después del filtro de adultos: {len(df):,}")

# 2. Niños y bebés
df["children"] = df["children"].fillna(0)

df = df[
    (df["children"] < 5) &
    (df["babies"] < 5)
].copy()

print(f"Después del filtro de niños y bebés: {len(df):,}")

# 3. ADR: eliminar precios extremos
df = df[
    (df["adr"] > 0) &
    (df["adr"] < 1000)
].copy()

print(f"Después del filtro ADR: {len(df):,}")

# 4. Estancias y ocupación válidas
df = df[
    (
        df["stays_in_week_nights"] +
        df["stays_in_weekend_nights"]
    ) > 0
].copy()

df = df[
    (
        df["adults"] +
        df["children"] +
        df["babies"]
    ) > 0
].copy()

print(f"Después de todos los filtros: {len(df):,}")

# Comparar con el CSV modificado
modified = pd.read_csv(DATA / "hotel_bookings_modified.csv")

print("\n" + "=" * 55)
print("COMPARACIÓN FINAL")
print("=" * 55)

print(f"Python: {len(df):,} registros")
print(f"CSV modificado: {len(modified):,} registros")

print(f"Diferencia: {len(df) - len(modified):,}")

if len(df) == len(modified):
    print("\nVERIFICACIÓN CORRECTA: ambos datasets tienen el mismo tamaño.")
else:
    print("\nATENCIÓN: los datasets tienen tamaños diferentes.")
