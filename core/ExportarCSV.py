from datetime import datetime

class ExportarCSV:
    def csv_ofac(self, con):
        ahora = datetime.now()

        # Formatear la fecha y hora como una cadena de texto
        cadena_fecha_hora = ahora.strftime("%Y%m%d%H%M%S")
        archivo_salida = f"tmp/descargaofaccsv_{cadena_fecha_hora}.csv"
        try:
            consulta = """
                COPY (
                    SELECT *
                    FROM ofac.tabla_cruce_dice
                    WHERE nombre_emisor IS NOT NULL
                    AND indice_dice_default > 0.8
                    ORDER BY indice_dice_default DESC, score_dice DESC
                ) TO STDOUT WITH CSV HEADER
            """
            with open(archivo_salida, "w", encoding="utf-8") as f:
                cur = con._connection.cursor()
                cur.copy_expert(consulta, f)
            return True

        except Exception as e:
            print(" Error exportando CSV:", e)
            return None
    def csv_semilla(self, con):
        ahora = datetime.now()

        # Formatear la fecha y hora como una cadena de texto
        cadena_fecha_hora = ahora.strftime("%Y%m%d%H%M%S")
        archivo_salida = f"tmp/descargacoincidencias_{cadena_fecha_hora}.csv"
        try:
            consulta = """
                COPY (
                    WITH cte AS (
                    SELECT DISTINCT ON (nombre_emisor, nombre_razon_social) * 
                    FROM ofac.coincidencias
                    ORDER BY nombre_emisor, nombre_razon_social, indice_dice_default DESC, dice_score DESC
                    )
                    SELECT * FROM cte
                    ORDER BY indice_dice_default DESC, dice_score DESC
                ) TO STDOUT WITH CSV HEADER
            """
            with open(archivo_salida, "w", encoding="utf-8") as f:
                cur = con._connection.cursor()
                cur.copy_expert(consulta, f)
            return True

        except Exception as e:
            print(" Error exportando CSV:", e)
            return None
        
    def csv_ofac_centro(self, con):
        ahora = datetime.now()

        # Formatear la fecha y hora como una cadena de texto
        cadena_fecha_hora = ahora.strftime("%Y%m%d%H%M%S")
        archivo_salida = f"tmp/ofa_centro_america{cadena_fecha_hora}.csv"
        try:
            consulta = """
                COPY (
                    SELECT DISTINCT ON (nombre_emisor) *
                    FROM ofac.tabla_cruce_dice_centro_america
                    WHERE nombre_emisor IS NOT NULL
                    AND indice_dice_default > 0.8
                    ORDER BY nombre_emisor, indice_dice_default DESC, score_dice DESC
                ) TO STDOUT WITH CSV HEADER
            """
            with open(archivo_salida, "w", encoding="utf-8") as f:
                cur = con._connection.cursor()
                cur.copy_expert(consulta, f)
            return True

        except Exception as e:
            print(" Error exportando CSV:", e)
            return None