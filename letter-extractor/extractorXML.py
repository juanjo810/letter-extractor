import xml.etree.ElementTree as ET
from pathlib import Path
import argparse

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
    estados_estrofa = {}

    for lyric in root.iter("lyric"):
        lyric_num = lyric.attrib.get("number")
        if lyric_num:
            estrofa_id = int(lyric_num)
            if estrofa_id not in estados_estrofa:
                estados_estrofa[estrofa_id] = {
                    "verso_actual": [],
                    "palabra_actual": ""
                }
            
        syllabic = lyric.findtext("syllabic")
        texto = lyric.findtext("text")

        if not texto:
            continue
        
        estado = estados_estrofa[estrofa_id]        
        if syllabic == "single":
            estado["verso_actual"].extend(separar_guiones(texto))

        elif syllabic == "begin":
            estado["palabra_actual"] = texto

        elif syllabic == "middle":
            estado["palabra_actual"] += texto

        elif syllabic == "end":
            estado["palabra_actual"] += texto
            estado["verso_actual"].extend(separar_guiones(estado["palabra_actual"]))
            estado["palabra_actual"] = ""

    for estrofa_id, estado in estados_estrofa.items():
        if estado["verso_actual"]:
            versos.append(" ".join(estado["verso_actual"]))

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

def escribir_txt(ruta_xml, versos, dir_salida):
    ruta_base = Path(ruta_xml).stem
    ruta_txt = dir_salida / f"{ruta_base}.txt"

    with open(ruta_txt, "w", encoding="utf-8") as f:
        for verso in versos:
            f.write(verso + "\n")

    return ruta_txt


def procesar_xml(ruta_entrada, dir_salida):
    """Procesa un fichero o directorio XML"""
    dir_salida.mkdir(parents=True, exist_ok=True)
    
    if ruta_entrada.is_file() and ruta_entrada.suffix.lower() in ['.xml']:
        # Fichero único
        print(f"📄 Procesando {ruta_entrada}")
        try:
            versos = extraer_letra_xml(ruta_entrada)
            if versos:
                salida = escribir_txt(ruta_entrada, versos, dir_salida)
                print(f"✅ {salida}")
            else:
                print(f"⚠️ Sin versos en {ruta_entrada}")
        except ET.ParseError as e:
            print(f"❌ Error parseando {ruta_entrada}: {e}")
            
    elif ruta_entrada.is_dir():
        # Directorio: buscar todos los .xml recursivamente
        print(f"📁 Procesando directorio {ruta_entrada}")
        xml_files = list(ruta_entrada.rglob("*.xml"))
        print(f"🔍 Encontrados {len(xml_files)} ficheros XML")
        
        for xml_file in xml_files:
            print(f"📄 Procesando {xml_file}")
            try:
                versos = extraer_letra_xml(xml_file)
                if versos:
                    salida = escribir_txt(xml_file, versos, dir_salida)
                    print(f"✅ {salida}")
                else:
                    print(f"⚠️ Sin versos en {xml_file}")
            except ET.ParseError as e:
                print(f"❌ Error parseando {xml_file}: {e}")
    else:
        print(f"❌ {ruta_entrada} no es fichero XML válido ni directorio")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrae letras de ficheros MusicXML")
    parser.add_argument("entrada", help="Fichero XML o directorio")
    parser.add_argument("-o", "--salida", default="lyrics_extraidos", 
                       help="Directorio de salida (default: lyrics_extraidos)")
    
    args = parser.parse_args()
    
    ruta_entrada = Path(args.entrada).resolve()
    dir_salida = Path(args.salida).resolve()
    
    procesar_xml(ruta_entrada, dir_salida)
    print("🎉 ¡Proceso completado!")
