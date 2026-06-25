import json
import fitz
import os
import sys

from ml.ml_predict import predecir_documento

print("AGENTE COORDINADOR EJECUTADO")


# ==================================
# 1. EXTRACCIÓN DE CARACTERÍSTICAS
# ==================================
def analizar_pdf(ruta_pdf):

    try:
        pdf = fitz.open(ruta_pdf)

        paginas = pdf.page_count
        metadata = pdf.metadata

        titulo = "SI" if metadata.get("title") else "NO"
        idioma = "SI" if metadata.get("language") else "NO"
        autor = "SI" if metadata.get("author") else "NO"
        productor = "SI" if metadata.get("producer") else "NO"

        texto_total = ""
        cantidad_imagenes = 0

        for pagina_num in range(pdf.page_count):
            pagina = pdf.load_page(pagina_num)
            texto_total += pagina.get_text()
            cantidad_imagenes += len(pagina.get_images())

        texto_extraible = "SI" if len(texto_total.strip()) > 100 else "NO"
        cantidad_texto = len(texto_total)

        # Score OCR (heurística)
        if cantidad_texto > 5000:
            score_ocr = 100
        elif cantidad_texto > 1000:
            score_ocr = 70
        elif cantidad_texto > 100:
            score_ocr = 40
        else:
            score_ocr = 0

        pdf.close()

        return {
            "archivo": os.path.basename(ruta_pdf),
            "paginas": paginas,
            "titulo": titulo,
            "idioma": idioma,
            "autor": autor,
            "productor": productor,
            "texto_extraible": texto_extraible,
            "score_ocr": score_ocr,
            "cantidad_imagenes": cantidad_imagenes,
            "cantidad_texto": cantidad_texto
        }

    except Exception as e:
        print("Error analizando PDF:", e)
        return None


# ==================================
# 2. SISTEMA BASADO EN REGLAS (IA SIMBÓLICA)
# ==================================
def evaluar_pdf(datos):

    score = 0
    recomendaciones = []

    if datos["titulo"] == "SI":
        score += 20
    else:
        recomendaciones.append("Agregar título al documento")

    if datos["texto_extraible"] == "SI":
        score += 25
    else:
        recomendaciones.append("Aplicar OCR al documento")

    if datos["autor"] == "SI":
        score += 15
    else:
        recomendaciones.append("Completar metadatos de autor")

    if datos["score_ocr"] >= 70:
        score += 20

    if datos["cantidad_texto"] > 1000:
        score += 10

    if datos["cantidad_imagenes"] > 0:
        score += 10
        recomendaciones.append("Verificar texto alternativo para imágenes")

    # Clasificación final
    if score >= 80:
        clasificacion = "Accesible"
    elif score >= 50:
        clasificacion = "Parcialmente Accesible"
    else:
        clasificacion = "No Accesible"

    return {
        "score": score,
        "clasificacion": clasificacion,
        "recomendaciones": recomendaciones
    }


# ==================================
# 3. ORQUESTADOR HÍBRIDO (REGLAS + ML)
# ==================================
def coordinar_analisis(ruta_pdf):

    # 1. extracción
    datos = analizar_pdf(ruta_pdf)

    if not datos:
        return None

    # 2. evaluación por reglas
    evaluacion = evaluar_pdf(datos)

    # 3. preparar entrada para ML
    ml_input = {
        "titulo": datos["titulo"],
        "autor": datos["autor"],
        "idioma": datos["idioma"],
        "productor": datos["productor"],
        "texto_extraible": datos["texto_extraible"],
        "score_ocr": datos["score_ocr"],
        "cantidad_imagenes": datos["cantidad_imagenes"],
        "cantidad_texto": datos["cantidad_texto"],
        "paginas": datos["paginas"]
    }

    # 4. predicción ML
    try:
        pred_ml = predecir_documento(ml_input)
    except Exception as e:
        print("Error ML:", e)
        pred_ml = "ERROR ML"

    # 5. resultado final híbrido
    resultado_final = {
        **datos,
        **evaluacion,
        "ml_prediccion": pred_ml
    }

    return resultado_final


# ==================================
# 4. EJECUCIÓN DESDE SPRING BOOT
# ==================================
if __name__ == "__main__":

    ruta_pdf = sys.argv[1]

    resultado = coordinar_analisis(ruta_pdf)

    print("\nRESULTADO FINAL\n")

    print(json.dumps(resultado, indent=2, ensure_ascii=False))