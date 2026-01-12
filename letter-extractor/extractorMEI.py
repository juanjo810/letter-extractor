import xml.etree.ElementTree as ET
from pathlib import Path

import argparse

NS = {"mei": "http://www.music-encoding.org/ns/mei"}

def cerrar_palabra(estado):
    if estado["palabra_actual"]:
        estado["verso_actual"].append(estado["palabra_actual"])
        estado["palabra_actual"] = ""

def cerrar_verso(verso_actual, versos):
    if verso_actual:
        versos.append(" ".join(verso_actual))


def extraer_versos_mei(ruta_mei):
    tree = ET.parse(ruta_mei)
    root = tree.getroot()

    versos_por_estrofa = {}
    estados_estrofa = {}

    section = root.find(".//mei:music/mei:body/mei:mdiv/mei:score/mei:section", NS)
    if section is None:
        print("⚠️ No se encontró la sección en el archivo MEI")
        return versos_por_estrofa
    
    for elem in section.iter():
      tag = elem.tag.split("}")[-1]
      
      if tag == "sb":
          for estrofa_id in list(estados_estrofa):
              estado = estados_estrofa[estrofa_id]
              cerrar_palabra(estado)
              cerrar_verso(estado["verso_actual"], versos_por_estrofa.setdefault(estrofa_id, []))
          estados_estrofa = {}
          continue

      if tag == "verse":
          verso_num = elem.attrib.get("n")
          if verso_num:
                estrofa_id = int(verso_num)
                if estrofa_id not in estados_estrofa:
                  estados_estrofa[estrofa_id] = {
                      "verso_actual": [],
                      "palabra_actual": ""
                  }

                for syl in elem.findall(".//mei:syl", NS):
                    texto = (syl.text or "").strip()
                    if not texto:
                        continue

                    wordpos = syl.attrib.get("wordpos")
                    estado = estados_estrofa[estrofa_id]

                    if wordpos == "s":
                        cerrar_palabra(estado)
                        estado["verso_actual"].append(texto)

                    elif wordpos == "i":
                        cerrar_palabra(estado)
                        estado["palabra_actual"] = texto

                    elif wordpos == "m":
                        estado["palabra_actual"] += texto
                        
                    elif wordpos == "t":
                        estado["palabra_actual"] += texto
                        cerrar_palabra(estado)

                    else:
                        cerrar_palabra(estado)
          


    # Cierre final
    for estrofa_id, estado in estados_estrofa.items():
        cerrar_palabra(estado)
        cerrar_verso(estado["verso_actual"], versos_por_estrofa.setdefault(estrofa_id, []))

    return versos_por_estrofa


def escribir_txt(ruta_mei, versos_por_estrofa, dir_salida):
    ruta_base = Path(ruta_mei).stem
    ruta_txt = dir_salida / f"{ruta_base}.txt"

    with open(ruta_txt, "w", encoding="utf-8") as f:
        for estrofa_id, versos in sorted(versos_por_estrofa.items()):
            f.write("\n")
            for verso in versos:
                f.write(verso + "\n")

    return ruta_txt

def procesar_mei(ruta_entrada, dir_salida):
    """Procesa un fichero o directorio MEI"""
    dir_salida.mkdir(parents=True, exist_ok=True)
    
    if ruta_entrada.is_file() and ruta_entrada.suffix.lower() == '.mei':
        # Fichero único
        print(f"📄 Procesando {ruta_entrada}")
        versos = extraer_versos_mei(ruta_entrada)
        if versos:
            salida = escribir_txt(ruta_entrada, versos, dir_salida)
            print(f"✅ {salida}")
        else:
            print(f"⚠️ Sin versos en {ruta_entrada}")
            
    elif ruta_entrada.is_dir():
        # Directorio: buscar todos los .mei recursivamente
        print(f"📁 Procesando directorio {ruta_entrada}")
        mei_files = list(ruta_entrada.rglob("*.mei"))
        print(f"🔍 Encontrados {len(mei_files)} ficheros MEI")
        
        for mei_file in mei_files:
            print(f"📄 Procesando {mei_file}")
            versos = extraer_versos_mei(mei_file)
            if versos:
                salida = escribir_txt(mei_file, versos, dir_salida)
                print(f"✅ {salida}")
            else:
                print(f"⚠️ Sin versos en {mei_file}")
    else:
        print(f"❌ {ruta_entrada} no es fichero MEI válido ni directorio")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrae versos de ficheros MEI")
    parser.add_argument("entrada", help="Fichero MEI o directorio")
    parser.add_argument("-o", "--salida", default="versos_extraidos", 
                       help="Directorio de salida (default: versos_extraidos)")
    
    args = parser.parse_args()
    
    ruta_entrada = Path(args.entrada).resolve()
    dir_salida = Path(args.salida).resolve()
    
    procesar_mei(ruta_entrada, dir_salida)
    print("🎉 ¡Proceso completado!")
