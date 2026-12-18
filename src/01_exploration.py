
from pathlib import Path
import pandas as pd

# --------------------------------------------------
# 1. CONFIGURACIÓN
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

csv_files = list(DATA_DIR.glob("*.csv"))

print("=" * 60)
print("HOTEL BOOKING - DATA EXPLORATION")
print("=" * 60)

if not csv_files:
    raise FileNotFoundError("No se han encontrado archivos CSV en data/")

# --------------------------------------------------
# 2. CARGA DE LOS DATASETS
# --------------------------------------------------

datasets = {}

for file in csv_files:
    df = pd.read_csv(file, low_memory=False)
    datasets[file.stem] = df

    print(f"\nDATASET: {file.name}")
    print("-" * 60)
    print(f"Observaciones: {df.shape[0]:,}")
    print(f"Variables: {df.shape[1]}")

    print("\nPrimeras filas:")
    print(df.head())

    print("\nTipos de variables:")
    print(df.dtypes)

    print("\nValores ausentes:")
    print(df.isnull().sum().sort_values(ascending=False).head(15))

    print(f"\nFilas duplicadas: {df.duplicated().sum():,}")

    print("\nEstadísticas descriptivas:")
    print(df.describe(include="all").T)

# --------------------------------------------------
# 3. COMPARACIÓN DE DATASETS
# --------------------------------------------------

print("\n" + "=" * 60)
print("COMPARACIÓN DE DATASETS")
print("=" * 60)

for name, df in datasets.items():
    print(f"{name}: {df.shape[0]:,} filas x {df.shape[1]} columnas")

print("\nExploración inicial completada.")
