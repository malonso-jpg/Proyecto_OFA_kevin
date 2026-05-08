import xmlschema
import pandas as pd
from typing import Optional


class ConversionXML:
    def __init__(self, con, table_name):
        """
        Procesador de XML para OFAC y almacenamiento en PostgreSQL.

        Args:
            con: instancia de tu clase conexion (con insert_muchos).
            table_name (str): nombre de la tabla destino.
        """
        self.con = con
        self.table_name = table_name

    def parse_xml(self, xml_file, xsd_file):
        """Valida un XML contra un XSD y devuelve un DataFrame con la información parseada."""
        schema = xmlschema.XMLSchema(xsd_file)
        if not schema.is_valid(xml_file):
            print(" El archivo XML no es válido.")
            return None

        xml_dict = schema.to_dict(xml_file)
        entries = xml_dict.get("sdnEntry", [])
        data = []

        for entry in entries:
            base = {
                "uid": entry.get("uid"),
                "first_name": entry.get("firstName", "").strip(),
                "last_name": entry.get("lastName", "").strip(),
                "title": entry.get("title", "").strip(),
                "sdn_type": entry.get("sdnType", "").strip(),
                "remarks": entry.get("remarks", "").strip(),
                "programs": ", ".join(entry.get("programList", {}).get("program", []))
            }

            for id_info in entry.get("idList", {}).get("id", [{}]):
                for alia in entry.get("akaList", {}).get("aka", [{}]):
                    for addres in entry.get("addressList", {}).get("address", [{}]):
                        for national in entry.get("nationalityList", {}).get("nationality", [{}]):
                            for cit in entry.get("citizenshipList", {}).get("citizenship", [{}]):
                                row = {
                                    **base,
                                    "id_type": id_info.get("idType", "").strip(),
                                    "id_number": id_info.get("idNumber", "").strip(),
                                    "id_country": id_info.get("idCountry", "").strip(),
                                    "alias_first": alia.get("firstName", "").strip(),
                                    "alias_last": alia.get("lastName", "").strip(),
                                    "address1": addres.get("address1", "").strip(),
                                    "city": addres.get("city", "").strip(),
                                    "country": addres.get("country", "").strip(),
                                    "nationality": national.get("country", "").strip(),
                                    "citizenship": cit.get("country", "").strip()
                                }
                                data.append(row)

        return pd.DataFrame(data)

    def procesar_centro_america(self, xml_file, xsd_file, export_csv):
        """Procesa el XML y genera un subset de Centroamérica, luego inserta en PostgreSQL."""
        df = self.parse_xml(xml_file, xsd_file)
        if df is None or df.empty:
            print(" No se generaron datos")
            return

        paises = ["Guatemala", "Nicaragua", "El Salvador", "Costa Rica"]
        df_centro = df[df["country"].str.contains("|".join(paises), case=False, na=False)].copy()

        df_centro["nombre_completo"] = df_centro["first_name"] + " " + df_centro["last_name"]
        df_centro["alias_completo"] = df_centro["alias_last"] + " " + df_centro["alias_first"]

        # Mantener solo columnas relevantes
        df_centro = df_centro[
            ["nombre_completo", "country", "alias_completo"]
        ]

        # Convertir DataFrame a lista de dicts para insert_muchos
        df_centro = df_centro.drop_duplicates()
        registros = df_centro.to_dict(orient="records")

        # Usar tu clase conexion
        self.con.insert_muchos(registros, self.table_name)

        if export_csv:
            df_centro.to_csv(export_csv, index=False)

        return len(df_centro)
