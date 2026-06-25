import pandas as pd
import os

# ==================================
# CONFIGURACIÓN
# ==================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

DATASET_ENTRADA = os.path.join(
    BASE_DIR,
    "resultados",
    "dataset_enriquecido.xlsx"
)

DATASET_SALIDA = os.path.join(
    BASE_DIR,
    "resultados",
    "dataset_evaluado.xlsx"
)

# ==================================
# CARGAR DATASET
# ==================================

print("Leyendo dataset...")

df = pd.read_excel(DATASET_ENTRADA)

print(f"Documentos encontrados: {len(df)}")
print(df.columns.tolist())

# ==================================
# EVALUACIÓN
# ==================================

for index, fila in df.iterrows():

    score = 0

    recomendaciones = []

    # -----------------------------
    # TÍTULO
    # -----------------------------

    if fila["titulo"] == "SI":
        score += 20
    else:
        recomendaciones.append(
            "Agregar título al documento"
        )

    # -----------------------------
    # TEXTO EXTRAÍBLE
    # -----------------------------

    if fila["texto_extraible"] == "SI":
        score += 25
    else:
        recomendaciones.append(
            "Aplicar OCR al documento"
        )

    # -----------------------------
    # AUTOR
    # -----------------------------

    if fila["autor"] == "SI":
        score += 15
    else:
        recomendaciones.append(
            "Completar metadatos de autor"
        )

    # -----------------------------
    # OCR
    # -----------------------------

    if fila["score_ocr"] >= 70:
        score += 20

    # -----------------------------
    # CANTIDAD DE TEXTO
    # -----------------------------

    if fila["cantidad_texto"] > 1000:
        score += 10

    # -----------------------------
    # IMÁGENES
    # -----------------------------

    if fila["cantidad_imagenes"] > 0:

        score += 10

        recomendaciones.append(
            "Verificar texto alternativo para imágenes"
        )

    # ==================================
    # CLASIFICACIÓN
    # ==================================

    if score >= 80:
        clasificacion = "Accesible"

    elif score >= 50:
        clasificacion = "Parcialmente Accesible"

    else:
        clasificacion = "No Accesible"

    # ==================================
    # GUARDAR RESULTADOS
    # ==================================

    df.loc[index, "score_final"] = score

    df.loc[
        index,
        "clasificacion_agente"
    ] = clasificacion

    df.loc[
        index,
        "recomendaciones"
    ] = "; ".join(recomendaciones)

# ==================================
# EXPORTAR
# ==================================

os.makedirs(
    os.path.dirname(DATASET_SALIDA),
    exist_ok=True
)

df.to_excel(
    DATASET_SALIDA,
    index=False
)

# ==================================
# RESUMEN
# ==================================

print("\nResumen:")

print(
    df["clasificacion_agente"]
    .value_counts()
)

print(
    f"\nArchivo generado:\n{DATASET_SALIDA}"
)

print("\nProceso finalizado")