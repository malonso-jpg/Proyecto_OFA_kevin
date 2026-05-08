#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import io
import os
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from datetime import date

# ====== CONFIG (cámbialo aquí) ======
OFAC_URL = "https://sanctionslistservice.ofac.treas.gov/changes/latest"
DOWNLOAD_DIR = "/home/malonso/Descargas"
OUTPUT_CSV = f"/data/{date.today()}_delta_entities.csv"
# ===================================


def download_latest_delta(url=OFAC_URL, download_dir=DOWNLOAD_DIR):
    """Descarga el delta más reciente de OFAC y devuelve la ruta al XML."""
    print(f"Descargando desde {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as resp:
        content_type = resp.headers.get("Content-Type", "")
        raw = resp.read()

    # Si viene como ZIP, extraer el primer XML
    if "zip" in content_type or raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as zf:
            xml_names = [n for n in zf.namelist() if n.endswith(".xml")]
            if not xml_names:
                raise ValueError("El ZIP no contiene ningún archivo .xml")
            xml_name = xml_names[0]
            out_path = os.path.join(download_dir, os.path.basename(xml_name))
            with zf.open(xml_name) as src, open(out_path, "wb") as dst:
                dst.write(src.read())
    else:
        # Intentar obtener nombre del header Content-Disposition
        disp = resp.headers.get("Content-Disposition", "")
        filename = None
        if "filename=" in disp:
            filename = disp.split("filename=")[-1].strip().strip('"')
        if not filename:
            filename = f"{date.today()}_delta.xml"
        out_path = os.path.join(download_dir, filename)
        with open(out_path, "wb") as f:
            f.write(raw)

    print(f"Archivo guardado en: {out_path}")
    basename = os.path.basename(out_path)
    fecha = basename.split("_")[0] if "_" in basename else "desconocida"
    print(f"Fecha del delta descargado: {fecha}")
    return out_path

NS = {"d": "https://www.treasury.gov/ofac/DeltaFile/1.0"}

HEADERS = [
    "Entity ID",
    "Action",
    "Name",
    "Country",
    "Entity Type",
    "Sanction Program",
    "Sanction Type",
    "Legal Authority",
]


def get_text(node, path, default=""):
    """Obtiene texto de un subnodo XPath con namespace."""
    if node is None:
        return default
    el = node.find(path, NS)
    if el is None or el.text is None:
        return default
    return el.text.strip()


def get_all_texts(node, path):
    """Obtiene lista de textos (limpios) para varios nodos."""
    if node is None:
        return []
    out = []
    for el in node.findall(path, NS):
        if el is not None and el.text:
            t = el.text.strip()
            if t:
                out.append(t)
    return out


def pick_first_formatted_full_name(entity_node):
    """
    Busca el primer formattedFullName en:
    names/name/translations/translation/formattedFullName
    """
    names = entity_node.find("d:names", NS)
    if names is None:
        return ""

    for name in names.findall("d:name", NS):
        # puede haber múltiples translations/translation
        for tr in name.findall("d:translations/d:translation", NS):
            ff = tr.find("d:formattedFullName", NS)
            if ff is not None and ff.text and ff.text.strip():
                return ff.text.strip()

    return ""


def uniq_join(values):
    """Quita duplicados preservando orden y une con ' | '."""
    seen = set()
    out = []
    for v in values:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return " | ".join(out)


def parse_entities_to_csv(input_xml, output_csv):
    # iterparse para no cargar todo si el XML crece
    context = ET.iterparse(input_xml, events=("end",))

    with open(output_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS)
        w.writeheader()

        for event, elem in context:
            # Procesa solo cuando cierre un <entity>
            if elem.tag == f"{{{NS['d']}}}entity":
                entity_id = elem.attrib.get("id", "").strip()
                action = (elem.attrib.get("action") or "update").strip()

                name = pick_first_formatted_full_name(elem)

                entity_type = get_text(elem, "d:generalInfo/d:entityType", "")

                countries = get_all_texts(elem, "d:addresses/d:address/d:country")
                print(f"Procesando Entity ID: {entity_id}, Countries: {countries}")
                sanctions_programs = get_all_texts(elem, "d:sanctionsPrograms/d:sanctionsProgram")
                sanctions_types = get_all_texts(elem, "d:sanctionsTypes/d:sanctionsType")
                legal_authorities = get_all_texts(elem, "d:legalAuthorities/d:legalAuthority")

                row = {
                    "Entity ID": entity_id,
                    "Action": action,
                    "Name": name,
                    "Country": uniq_join(countries),
                    "Entity Type": entity_type,
                    "Sanction Program": uniq_join(sanctions_programs),
                    "Sanction Type": uniq_join(sanctions_types),
                    "Legal Authority": uniq_join(legal_authorities),
                }

                w.writerow(row)

                # liberar memoria
                elem.clear()

    print(f"OK -> CSV generado: {output_csv}")


if __name__ == "__main__":
    input_xml = download_latest_delta()
    parse_entities_to_csv(input_xml, OUTPUT_CSV)