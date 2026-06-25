import fitz
import os
import pandas as pd

# ==========================
# CONFIGURACIÓN
# ==========================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATASET = os.path.join(BASE_DIR, "dataset", "dataset.csv")
CARPETA_PDFS = os.path.join(BASE_DIR, "documentos")
SALIDA = os.path.join(BASE_DIR, "resultados", "dataset_enriquecido.xlsx")

# ==========================
# LEER DATASET
# ==========================

df = pd.read_csv(DATASET, sep=';')

print(df.columns.tolist())

resultados = []

# ==========================
# PROCESAR PDFS
# ==========================

for _, fila in df.iterrows():

    archivo = fila["archivo"]

    clase = fila["clase_real"]

    if clase == "accesible":
        carpeta = "accesibles"
    else:
        carpeta = "no_accesibles"

    ruta_pdf = os.path.join(
        CARPETA_PDFS,
        carpeta,
        archivo
    )

    print(f"Procesando {archivo}")

    try:

        print(f"Ruta PDF: {ruta_pdf}")

        print("Existe archivo:", os.path.exists(ruta_pdf))

        pdf = fitz.open(ruta_pdf)

        paginas = pdf.page_count

        metadata = pdf.metadata

        autor = metadata.get("author")
        
        productor = metadata.get("producer")
        # ---------------------
        # TÍTULO
        # ---------------------

        titulo = metadata.get("title")

        tiene_titulo = "SI" if titulo else "NO"

        # ---------------------
        # IDIOMA
        # ---------------------

        idioma = metadata.get("language")

        tiene_idioma = "SI" if idioma else "NO"

        # ---------------------
        # TEXTO EXTRAÍBLE
        # ---------------------

        texto_total = ""
        texto_total = ""
        cantidad_imagenes = 0

        for pagina_num in range(pdf.page_count):
            pagina = pdf.load_page(pagina_num)

            texto_total += pagina.get_text()

            cantidad_imagenes += len(pagina.get_images())

        texto_extraible = (
            "SI"
            if len(texto_total.strip()) > 100
            else "NO"
        )

        # ---------------------
        # SCORE OCR
        # ---------------------

        cantidad_texto = len(texto_total)

        if cantidad_texto > 5000:
            score_ocr = 100

        elif cantidad_texto > 1000:
            score_ocr = 70

        elif cantidad_texto > 100:
            score_ocr = 40

        else:
            score_ocr = 0

        cantidad_imagenes = 0

        for pagina in pdf:
            cantidad_imagenes += len(pagina.get_images())

        resultado = fila.to_dict()

        resultado["paginas"] = paginas
        resultado["titulo"] = tiene_titulo
        resultado["idioma"] = tiene_idioma
        resultado["texto_extraible"] = texto_extraible
        resultado["score_ocr"] = score_ocr
        resultado["autor"] = "SI" if autor else "NO"
        resultado["productor"] = "SI" if productor else "NO"
        resultado["cantidad_imagenes"] = cantidad_imagenes
        resultado["cantidad_texto"] = len(texto_total)

        pdf.close()
        
        resultados.append(resultado)

    except Exception as e:

        print(f"Error: {archivo}")
        print(e)

# ==========================
# EXPORTAR
# ==========================

resultado_df = pd.DataFrame(resultados)

os.makedirs(os.path.dirname(SALIDA), exist_ok=True)

resultado_df.to_excel(
    SALIDA,
    index=False
)

print("Proceso finalizado")