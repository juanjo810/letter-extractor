import xml.etree.ElementTree as ET
from pathlib import Path

from sympy import root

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


def escribir_txt(ruta_mei, versos_por_estrofa):
    ruta_mei = Path(ruta_mei)
    ruta_txt = ruta_mei.with_suffix(".txt")

    with open(ruta_txt, "w", encoding="utf-8") as f:
        for estrofa_id, versos in sorted(versos_por_estrofa.items()):
            f.write("\n")
            for verso in versos:
                f.write(verso + "\n")

    return ruta_txt


if __name__ == "__main__":
    ruta = "../PT-1999-XX-DM-024.mei"
    versos = extraer_versos_mei(ruta)

    if not versos:
        print("⚠️ No se extrajeron versos")
    else:
        salida = escribir_txt(ruta, versos)
        print(f"✅ Texto generado en: {salida}")
