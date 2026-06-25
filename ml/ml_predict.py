import joblib
import pandas as pd
import os

# ==========================
# RUTA MODELO
# ==========================
BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "modelo_accesibilidad.pkl"
)

print("MODEL PATH:", MODEL_PATH)
print("EXISTS:", os.path.exists(MODEL_PATH))

model = joblib.load(MODEL_PATH)


# ==========================
# FUNCIÓN DE PREDICCIÓN
# ==========================
def predecir_documento(data):

    df = pd.DataFrame([data])

    map_si_no = {"SI": 1, "NO": 0}

    for col in ["titulo", "autor", "idioma", "productor", "texto_extraible"]:
        df[col] = df[col].map(map_si_no)

    X = df[
        [
            "titulo",
            "autor",
            "idioma",
            "productor",
            "texto_extraible",
            "score_ocr",
            "cantidad_imagenes",
            "cantidad_texto",
            "paginas"
        ]
    ]

    return model.predict(X)[0]