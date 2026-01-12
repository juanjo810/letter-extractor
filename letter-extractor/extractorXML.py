import xml.etree.ElementTree as ET
from pathlib import Path

# ---------------------------
# EXTRACCIÓN DESDE <words>
# ---------------------------

def extraer_desde_words(root):
    versos = []

    for w in root.iter("words"):
        texto = (w.text or "").strip()
        versos.append(texto)

    # eliminamos versos completamente vacíos SOLO si están al principio o final
    while versos and versos[0] == "":
        versos.pop(0)
    while versos and versos[-1] == "":
        versos.pop()

    return versos


# ---------------------------
# EXTRACCIÓN DESDE <lyric>
# ---------------------------

def separar_guiones(palabra):
    return [p for p in palabra.split("_") if p]


def extraer_desde_lyrics(root):
    versos = []
    verso_actual = []
    palabra_actual = ""

    for lyric in root.iter("lyric"):
        syllabic = lyric.findtext("syllabic")
        texto = lyric.findtext("text")

        if not texto:
            continue

        if syllabic == "single":
            verso_actual.extend(separar_guiones(texto))

        elif syllabic == "begin":
            palabra_actual = texto

        elif syllabic == "middle":
            palabra_actual += texto

        elif syllabic == "end":
            palabra_actual += texto
            verso_actual.extend(separar_guiones(palabra_actual))
            palabra_actual = ""

    if verso_actual:
        versos.append(" ".join(verso_actual))

    return versos


# ---------------------------
# FUNCIÓN PRINCIPAL
# ---------------------------

def extraer_letra_xml(xml_path):
    root = ET.parse(xml_path)
    versos = []
    versos = extraer_desde_lyrics(root)
    versos.extend(extraer_desde_words(root))

    return versos


# ---------------------------
# ESCRITURA A TXT
# ---------------------------

def escribir_txt(ruta_xml, versos):
    ruta_base = Path(ruta_xml).stem
    ruta_txt = f"{ruta_base}.txt"

    with open(ruta_txt, "w", encoding="utf-8") as f:
        for verso in versos:
            f.write(verso + "\n")

    return ruta_txt


if __name__ == "__main__":
    xml_path = "../MX-1951-00-VM-00002.musicxml.xml"
    versos = extraer_letra_xml(xml_path)
    salida = escribir_txt(xml_path, versos)
    print(f"✅ Archivo generado: {salida}")
