import pandas as pd
import joblib
import os

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report

# ==========================
# RUTA DATASET
# ==========================
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

DATASET_PATH = os.path.join(
    BASE_DIR,
    "resultados",
    "dataset_evaluado.xlsx"
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "modelo_accesibilidad.pkl"
)

# ==========================
# CARGAR DATASET
# ==========================
df = pd.read_excel(DATASET_PATH)

# ==========================
# PREPROCESAMIENTO
# ==========================
map_si_no = {"SI": 1, "NO": 0}

for col in ["titulo", "autor", "idioma", "productor", "texto_extraible"]:
    df[col] = df[col].map(map_si_no)

df = df.dropna()

# ==========================
# FEATURES Y TARGET
# ==========================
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

y = df["clase_real"]

# ==========================
# TRAIN / TEST
# ==========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# ==========================
# MODELO
# ==========================
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# ==========================
# EVALUACIÓN
# ==========================
y_pred = model.predict(X_test)

print(classification_report(y_test, y_pred))

# ==========================
# GUARDAR MODELO
# ==========================
os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

joblib.dump(model, MODEL_PATH)

print("Modelo guardado en:", MODEL_PATH)