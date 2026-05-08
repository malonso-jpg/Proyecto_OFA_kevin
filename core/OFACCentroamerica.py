import pandas as pd
class OFACCentro:
    def __init__(self,con, batch_size= 100000):
        self.batch_size = batch_size
        self.con = con
    def insertar_cruces_centro_america(self):
        """
        Inserta en la tabla de cruces OFAC vs proveedores por lotes.
        
        Args:
            con: instancia de la clase conexion (funcionesPostgres.py).
            batch_size: número de proveedores a procesar por lote.
        """
        # 1. Contar proveedores
        count_query = 'SELECT COUNT(*) FROM ofac."cat_proveedores";'
        ok, result = self.con.query_simple(count_query)
        if not ok:
            print(" Error al contar proveedores")
            return
        
        total_proveedores = result[0][0]
        print(f"📊 Total proveedores: {total_proveedores}")

        # 2. Procesar en lotes
        for offset in range(0, total_proveedores, self.batch_size):
            print(f"🔄 Procesando lote {offset} - {offset+self.batch_size}...")

            insert_query = f"""
            INSERT INTO ofac."tabla_cruce_dice_centro_america"
                (rfc_emisor, nombre_emisor, nombre_razon_social, cadena_limpia_uno, cadena_limpia_dos, country)
            SELECT c."RFC_EMISOR", 
                c."NAME_EMISOR", 
                v.nombre_completo, 
                p.texto_procesado1, 
                p.texto_procesado2, 
                v.country
            FROM ofac."centro_america" v
            CROSS JOIN (
                SELECT "RFC_EMISOR", "NAME_EMISOR"
                FROM ofac."cat_proveedores"
                ORDER BY "RFC_EMISOR"
                OFFSET {offset} LIMIT {self.batch_size}
            ) c,
            LATERAL ofac.procesar_texto_especial(c."NAME_EMISOR", v.nombre_completo) AS p(texto_procesado1, texto_procesado2);
            """

            self.con.query_simple_sin_return(insert_query)

        print("✅ Cruces insertados en tabla_cruce_dice_centro_america")
    
    def actualizar_scores_dice(self):
        """
        Actualiza los campos score_dice e indice_dice_default en lotes.
        
        Args:
            con: instancia de la clase conexion (funcionesPostgres.py).
            batch_size: número de filas a procesar por lote.
        """
        con = 0
        while True:
            update_query = f"""
            WITH cte AS (
                SELECT ctid
                FROM ofac.tabla_cruce_dice_centro_america
                WHERE score_dice IS NULL OR indice_dice_default IS NULL
                LIMIT {self.batch_size}
            )
            UPDATE ofac.tabla_cruce_dice_centro_america t
            SET score_dice = ofac.indice_dice(cadena_limpia_uno, cadena_limpia_dos),
                indice_dice_default = ofac.indice_dice_default(cadena_limpia_uno, cadena_limpia_dos)
            FROM cte
            WHERE t.ctid = cte.ctid;
            """

            result = self.con.query_simple_sin_return(update_query)

            # Revisar cuántas filas se actualizaron
            check_query = """
            SELECT COUNT(*) 
            FROM ofac.tabla_cruce_dice_centro_america
            WHERE score_dice IS NULL OR indice_dice_default IS NULL;
            """
            ok, res = self.con.query_simple(check_query)
            if not ok:
                print("❌ Error al contar filas restantes")
                break

            remaining = res[0][0]
            if(con == 0 or remaining == 1_000_000):
                print(f"🔄 Filas pendientes: {remaining}")

            if remaining == 0:
                break
            con = con+1

        print("✅ Actualización completada")
    def generar_insercciones_centro_america(self, con):
        """
        Genera inserciones en la tabla nuevas_coincidencias
        a partir de los CSVs de Centroamérica y México.

        Args:
            con: instancia activa de la clase conexion (funcionesPostgres.py)
        """
        # Cargar CSVs
        df_centro_america = pd.read_csv(
            "tmp/ofac_centroamerica.csv"
        )
        df_mexico = pd.read_csv("tmp/ofac_resumen.csv")

        # Limpiar DataFrame centroamérica
        if "Unnamed: 0" in df_centro_america.columns:
            df_centro_america = df_centro_america.drop("Unnamed: 0", axis=1)
        if "alias_completo" in df_centro_america.columns:
            df_centro_america = df_centro_america.drop("alias_completo", axis=1)

        # Agregar columnas RFC y CURP vacías
        df_centro_america.insert(0, "curp", "")
        df_centro_america.insert(0, "rfc", "")

        # Homologar nombre de columnas
        df_centro_america.rename(columns={"nombre_completo": "nombre_razon_social"}, inplace=True)

        # Agregar campo country en México
        df_mexico["country"] = "Mexico"

        # Concatenar ambos
        frames = [df_mexico, df_centro_america]
        df_resulto = pd.concat(frames, ignore_index=True)

        # Mapear países a letras
        mapa_paises = {
            "Mexico": "M",
            "Guatemala": "G",
            "Nicaragua": "N",
            "El Salvador": "E",
            "Costa Rica": "C",
        }
        df_resulto["country"] = df_resulto["country"].map(mapa_paises).fillna(" ")

        # Agregar fecha actual
        df_resulto["fecha"] = pd.to_datetime("today").date()

        # Seleccionar columnas finales
        columnas_finales = ["rfc", "curp", "nombre_razon_social", "country", "fecha"]
        df_final = df_resulto[columnas_finales]
        df_final = df_final.fillna("")
        # Convertir a lista de dicts
        registros = df_final.to_dict(orient="records")
        con.insert_muchos(registros, "ofac.nuevas_coincidencias")
        print(f"          ✅ {len(registros)} registros insertados en nuevas_coincidencias")