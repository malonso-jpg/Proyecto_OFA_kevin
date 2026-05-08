import pandas as pd
import logging
logger = logging.getLogger(__name__)

class ObtenerSemillas:
    def __init__(self, path_ofac_csv, con):
        self.path_ofac_csv = path_ofac_csv
        self.con = con
    def valores_unicos(self):
        diez_posiciones = []
        df = pd.read_csv(self.path_ofac_csv)
        # Filtrar filas donde ambas columnas no son NaN
        df_filtrado = df[df['rfc'].notna() | df['curp'].notna()]
        #resetea el índice
        df = df_filtrado.reset_index(drop=True)
        # Encontrar índices de filas donde tanto 'rfc' como 'curp' no son NaN
        df_con_valores = df[(df['rfc'].notna()) & (df['curp'].notna())]
        df_limpio = df_con_valores.reset_index(drop=True)
        for index, fila in df_limpio.iterrows():
            rfc = str(fila['rfc'])
            Nombre = str(fila['nombre_razon_social'])
            rfcs = rfc[:10]
            diez_posiciones.append({'posiciones': rfcs,'Nombre': Nombre})
    
        df_con_valores1 = df[(df['rfc'].notna()) & (df['curp'].isna())]
        df_limpio1 = df_con_valores1.reset_index(drop=True)
        for index, fila in df_limpio1.iterrows():
            rfc = str(fila['rfc'])
            Nombre = str(fila['nombre_razon_social'])
            rfcs = rfc[:10]
            diez_posiciones.append({'posiciones': rfcs,'Nombre': Nombre})

        df_con_valores2 = df[(df['rfc'].isna()) & (df['curp'].notna())]
        df_limpio2 = df_con_valores2.reset_index(drop=True)
        for index, fila in df_limpio2.iterrows():
            curp = str(fila['curp'])
            Nombre = str(fila['nombre_razon_social'])
            curps = curp[:10]
            diez_posiciones.append({'posiciones': curps,'Nombre': Nombre})
    
    

        # Convertir la lista en un DataFrame
        dff = pd.DataFrame(diez_posiciones, columns=['posiciones', 'Nombre'])


        #df_limpio4 = dff.drop_duplicates(subset='posiciones', keep='first')

        # Resetear los índices del DataFrame después de eliminar duplicados
        #df_limpio_reset = df_limpio4.reset_index(drop=True)

        #df_limpio_reset


        # Preparar y ejecutar la consulta SQL para cada fila
        datos = [
            {"valores_unicos": fila["posiciones"], "nombre_razon_social": fila["Nombre"]}
            for _, fila in dff.iterrows()
        ]
        self.con.insert_muchos(datos, "ofac.valores_unicos")
    def solo_rz(self):
        logger.info("=== Iniciando proceso solo_rz ===")
        print("=== Iniciando proceso solo_rz ===")

        # Leer CSV
        logger.info(f"Leyendo archivo CSV: {self.path_ofac_csv}")
        df = pd.read_csv(self.path_ofac_csv)
        logger.info(f"Archivo cargado con {len(df)} registros")

        # Filtrar sin RFC y sin CURP
        df_con_valores_vacios = df[(df["rfc"].isna()) & (df["curp"].isna())]
        df_limpio = df_con_valores_vacios.reset_index(drop=True)
        logger.info(f"Filtrados {len(df_limpio)} registros SIN RFC y SIN CURP")

        # Preparar lista de razones sociales
        razon_social = []
        for index, fila in df_limpio.iterrows():
            if index % 10000 == 0 and index > 0:  # log cada 10k filas
                logger.info(f"Procesadas {index} filas...")
            razon = str(fila["nombre_razon_social"])
            razon_social.append({"Nombre_razon_social": razon})

        # Convertir la lista en DataFrame
        dff1 = pd.DataFrame(razon_social)
        logger.info(f"Lista de razones sociales transformada en DataFrame con {len(dff1)} filas")

        # Convertir a lista de diccionarios para insert
        datos = [
            {"nombre_razon_social": fila["Nombre_razon_social"]}
            for _, fila in dff1.iterrows()
        ]

        logger.info(f"Insertando {len(datos)} registros en ofac.tabla_no_rfc_no_curp...")
        self.con.insert_muchos(datos, "ofac.tabla_no_rfc_no_curp")
        logger.info("=== Proceso solo_rz finalizado ===")