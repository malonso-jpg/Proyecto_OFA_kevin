

from datetime import datetime # permite trabajar con fechas y horas en Python
import time
import logging
import multiprocessing
#CLASES
from core.Web import Web
from core.ConversionPDF import ConversionPDF
from core.funcionesPostgres import conexion
from core.OFACList import OFACList
from core.ObtenerSemillas import ObtenerSemillas
from core.ExportarCSV import ExportarCSV
from core.ConversionXML import ConversionXML
from core.OFACCentroamerica import OFACCentro

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger(__name__)

ruta_descargas = 'tmp/'

def worker(worker_id, total_workers, batch_size=50000):
    """
    Proceso worker que actualiza una partición de la tabla_cruce_dice
    usando la condición id % total_workers = worker_id
    """
    with conexion() as con:
        if not con:
            logger.error("❌ No se pudo conectar a la base de datos")
            return

        logger.info(f"Worker {worker_id} iniciado (procesará filas con id % {total_workers} = {worker_id})")

        total_actualizadas = 0
        while True:
            query = f"""
                UPDATE ofac.tabla_cruce_dice
                SET score_dice = ofac.indice_dice(cadena_limpia_uno, cadena_limpia_dos),
                    indice_dice_default = ofac.indice_dice_default(cadena_limpia_uno, cadena_limpia_dos)
                WHERE id_no IN (
                    SELECT id_no FROM ofac.tabla_cruce_dice
                    WHERE (id_no % {total_workers}) = {worker_id}
                      AND (score_dice IS NULL OR indice_dice_default IS NULL)
                    LIMIT {batch_size}
                )
                RETURNING id_no;
            """
            result = con.query_simple(query)

            if not result[0]:
                logger.error(f"❌ Error en worker {worker_id}")
                break

            filas = result[1]
            if not filas:
                logger.info(f"✅ Worker {worker_id} terminó. Total actualizadas: {total_actualizadas}")
                break

            total_actualizadas += len(filas)
            logger.info(f"✔ Worker {worker_id} actualizó {len(filas)} (Acumulado: {total_actualizadas})")

def actualizar_en_paralelo(total_workers=4, batch_size=50000):
    """
    Lanza múltiples workers en paralelo para acelerar el UPDATE
    """
    logger.info(f"=== Iniciando actualización en paralelo con {total_workers} workers ===")
    procesos = []
    for worker_id in range(total_workers):
        p = multiprocessing.Process(target=worker, args=(worker_id, total_workers, batch_size))
        procesos.append(p)
        p.start()

    for p in procesos:
        p.join()

    logger.info("=== Actualización en paralelo finalizada ===")
def main():
    ruta_sdn_xml = f"{ruta_descargas}sdn.xml"
    ruta_sdn_pdf = f"{ruta_descargas}sdnlist.pdf"
    ruta_sdn_limpia = f"{ruta_descargas}sdnlist.txt"
    archivos_csv_salida = f"{ruta_descargas}ofac_resumen.csv"
    web = Web()
    descargo = web.buscar(ruta_sdn_xml, ruta_sdn_pdf)
    fecha_descarga= datetime.now()
    if(descargo != False):
        print('Consultamos ultima fecha de actualización')
        fecha_hora_pagina= datetime.now()
        with conexion() as con:
            consulta_fecha = con.query_simple("SELECT last_update FROM ofac.sanciones  ORDER BY Id DESC LIMIT 1;")
            print(consulta_fecha)

            if (consulta_fecha[0] == True and consulta_fecha[1]):
                valor = consulta_fecha[1][0][0]
                if(valor != descargo):
                    print("Fecha es ==")
                print("archivos_fecha",valor, descargo)
                if(valor != descargo):
                    print("Convertimos el PDF a txt")
                    convertir = ConversionPDF(ruta_sdn_pdf, ruta_sdn_limpia)
                    convertir.leer_pdf_y_guardar_txt()
                    convertir.modificar_texto()
                    convertir.eliminar_frases_con_saltos()
                    convertir.puntoycoma()
                    convertir.puntoycomatres()
                    convertir.eliminar_ultima_coincidencia()
                    convertir.eliminar_coincidencia_al_principio()

                    logger.info("1) Generando CSV OFAC...")
                    OfacList = OFACList(ruta_sdn_limpia, archivos_csv_salida)
                    OfacList.generar_csv_ofac()

                    logger.info("2) Procesando semillas...")
                    semillas = ObtenerSemillas(archivos_csv_salida, con)
                    logger.info("   - Limpiando tabla valores_unicos...")
                    con.query_simple_sin_return("TRUNCATE ofac.valores_unicos;")
                    semillas.valores_unicos()

                    logger.info("3) Insertando coincidencias...")
                    try:
                        con.query_simple_sin_return("SELECT ofac.insertar_coincidencias();")
                        logger.info("   - Coincidencias insertadas con éxito")
                    except Exception as e:
                        logger.error(f"   - Error al insertar coincidencias: {e}")
                        con._connection.rollback()

                    logger.info("4) Procesando tabla_no_rfc_no_curp...")
                    con.query_simple_sin_return("TRUNCATE ofac.tabla_no_rfc_no_curp;")
                    logger.info("5) Procesando tabla_no_rfc_no_curp...")
                    semillas.solo_rz()

                    logger.info("5) Contando registros en valores_unicos...")
                    count_valores_unicos = 0
                    result = con.query_simple("SELECT COUNT(*) FROM ofac.valores_unicos")
                    if result[0] and result[1]:
                        count_valores_unicos = result[1][0][0]
                    logger.info(f"   - valores_unicos: {count_valores_unicos}")

                    logger.info("6) Contando registros en tabla_no_rfc_no_curp...")
                    count_solo_rz = 0
                    result2 = con.query_simple("SELECT COUNT(*) FROM ofac.tabla_no_rfc_no_curp")
                    if result2[0] and result2[1]:
                        count_solo_rz = result2[1][0][0]
                    logger.info(f"   - tabla_no_rfc_no_curp: {count_solo_rz}")

                    logger.info("7) Insertando registro en sanciones...")
                    datos_insert = {
                        "last_update": descargo,
                        "fecha_registrada": fecha_hora_pagina,
                        "fecha_hora_descarga_archivo": fecha_descarga,
                        "numerodecaso_rfc_curp": count_valores_unicos,
                        "numerodecaso_sin_rfc_curp": count_solo_rz
                    }
                    con.insert(datos_insert, "ofac.sanciones")

                    logger.info("8) Insertando tabla_cruce_dice...")
                    con.query_simple_sin_return("SELECT ofac.insertar_tabla_cruce_dice();")

                    logger.info("9) Actualizando tabla_cruce_dice con score_dice e indice_dice_default...")
                    con.query_simple_sin_return("UPDATE ofac.tabla_cruce_dice SET score_dice = ofac.indice_dice(cadena_limpia_uno, cadena_limpia_dos), indice_dice_default = ofac.indice_dice_default(cadena_limpia_uno, cadena_limpia_dos)")
                    #actualizar_en_paralelo(total_workers=4, batch_size=50000)

                    logger.info("10) Exportando CSV...")
                    export = ExportarCSV()
                    export.csv_ofac(con)

                    logger.info("=== Proceso OFAC finalizado ===")
                    logger.info("11) Exportando semilla")
                    export.csv_semilla(con)

                    #Datos Centro America
                    rura_xml_esquema = f"{ruta_descargas}xml.xsd"
                    logger.info("12) Iniciando proceso para CENTRO AMERICA")
                    centro = ConversionXML(con, 'ofac.centro_america')
                    centro.procesar_centro_america(ruta_sdn_xml,rura_xml_esquema, 'tmp/ofac_centroamerica.csv')

                    ofac_centro = OFACCentro(con)
                    logger.info("13) Insertando tabla_cruce_dice_centro_america...")
                    ofac_centro.insertar_cruces_centro_america()
                    logger.info("14) Actualizando tabla_cruce_dice_centro_america con score_dice e indice_dice_default...")
                    con.query_simple_sin_return('UPDATE ofac.tabla_cruce_dice_centro_america SET score_dice = ofac.indice_dice(cadena_limpia_uno, cadena_limpia_dos), indice_dice_default = ofac.indice_dice_default(cadena_limpia_uno, cadena_limpia_dos)')
                    #ofac_centro.actualizar_scores_dice() #tarda mucho no me gusta
                    export.csv_ofac_centro(con)
                    ofac_centro.generar_insercciones_centro_america(con)

            else:
                print("sin datos")


main()