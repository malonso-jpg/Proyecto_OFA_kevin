import psycopg2
from psycopg2 import Error
import psycopg2.extras
import os
import traceback
from dotenv import load_dotenv

load_dotenv()
class conexion:
    _connection = None

    def __enter__(self):
        try:
            self._connection = psycopg2.connect(
                user=os.getenv('USER1'), password=os.getenv('PASSW'), host=os.getenv('HOST'), database=os.getenv('DB'), port=os.getenv('PUERTO')
            )
            if self._connection:
                return self
            else:
                print("ERROR: No se pudo conectar a PostgreSQL.")
                return None
        except Error as e:
            print("ERROR al conectar a PostgreSQL:", e)
            return None

    def __exit__(self, exc_type, exc_value, traceback):
        if self._connection is not None:
            try:
                self._connection.close()
                #print("Conexión cerrada con éxito a PostgreSQL.")
            except Error as e:
                print("Error al cerrar la conexión a PostgreSQL:", e)

    def insert(self, datos, tabla):
        try:
            cursor = self._connection.cursor()
            columnas = ', '.join(datos.keys())
            marcadores = ', '.join(['%s'] * len(datos))
            query = f"INSERT INTO {tabla} ({columnas}) VALUES ({marcadores})"
            cursor.execute(query, tuple(datos.values()))
            self._connection.commit()
            return True
        except Error as e:
            error_info = traceback.format_exc()
            print(error_info, tuple(datos.values()), tabla)
            return str(error_info)

    def insert_muchos(self, datos, tabla):
        try:
            cursor = self._connection.cursor()
            columnas = ', '.join(datos[0].keys())
            marcadores = ', '.join(['%s'] * len(datos[0]))
            query = f"INSERT INTO {tabla} ({columnas}) VALUES ({marcadores})"
            batch_size = 10000
            for i in range(0, len(datos), batch_size):
                batch_data = datos[i:i+batch_size]
                values = [tuple(dato.values()) for dato in batch_data]
                cursor.executemany(query, values)
            self._connection.commit()
            return True
        except Error as e:
            self._connection.rollback()
            error_info = traceback.format_exc()
            muestra = tuple(datos[0].values()) if datos else "(vacío)"
            print(error_info, muestra, tabla)
            return str(error_info)

    def query(self, datos_nesesito, tabla, where=None):
        try:
            consulta = f"SELECT {datos_nesesito} FROM {tabla}"
            if where:
                consulta += f" WHERE {where}"
            cursor = self._connection.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cursor.execute(consulta)
            result = cursor.fetchall()
            return [True, result]
        except Error as e:
            print("ERROR al ejecutar consulta en PostgreSQL:", e)
            return [False, str(e)]
    def query_simple(self, consulta):
        try:
            cursor = self._connection.cursor(cursor_factory=psycopg2.extras.DictCursor)
            cursor.execute(consulta)
            result = cursor.fetchall()
            return [True, result]
        except Error as e:
            print("ERROR al ejecutar consulta en PostgreSQL:", e)
            return [False, str(e)]
    def query_simple_sin_return(self, consulta):
        try:
            cursor = self._connection.cursor()
            cursor.execute(consulta)
            self._connection.commit()
            return [True]
        except Error as e:
            print("ERROR al ejecutar consulta en PostgreSQL:", e)
    def update(self, datos, tabla, where_clause=None):
        try:
            cursor = self._connection.cursor()
            set_clause = ', '.join([f"{columna} = %s" for columna in datos.keys()])
            query = f"UPDATE {tabla} SET {set_clause}"
            if where_clause:
                query += f" WHERE {where_clause}"
            cursor.execute(query, tuple(datos.values()))
            self._connection.commit()
            return True
        except Error as e:
            error_info = traceback.format_exc()
            return str(error_info)

    def delete(self, tabla, where):
        try:
            cursor = self._connection.cursor()
            consulta = f"DELETE FROM {tabla}"
            if(where):
                consulta += f" WHERE {where}"
            cursor.execute(consulta)
            self._connection.commit()
            return True
        except Error as e:
            error_info = traceback.format_exc()
            return str(error_info)
