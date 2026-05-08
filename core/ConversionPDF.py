import PyPDF2
import re

class ConversionPDF:
    def __init__(self, ruta_pdf, ruta_txt):
        self.ruta_pdf = ruta_pdf
        self.ruta_txt = ruta_txt
        self.leer_pdf_y_guardar_txt()

    def leer_pdf_y_guardar_txt(self):
        with open(self.ruta_pdf, 'rb') as archivo_pdf:
            lector_pdf = PyPDF2.PdfReader(archivo_pdf)
            texto_completo = []
            for pagina in lector_pdf.pages:
                texto_completo.append(pagina.extract_text())
        
        texto_completo = '\n'.join(texto_completo) if texto_completo else ""
        
        # Guardar el texto extraído en un archivo TXT
        with open(self.ruta_txt, 'w', encoding='utf-8') as archivo_txt:
            archivo_txt.write(texto_completo)

        return texto_completo
    def modificar_texto(self):
        with open(self.ruta_txt, 'r', encoding='utf-8') as archivo:
            contenido = archivo.read()
        
        # Borrar todo lo anterior a la frase especificada, incluida la frase
        inicio_frase = "Users are advised to check the Federal Register\nand this electronic publication routinely for\nadditional names or other changes to the SDN\nList"
        fin_frase = "_________________________________"
        contenido = contenido.split(inicio_frase)[-1]  # Conservar todo desde la frase hasta el final
        
        # Reemplazar punto seguido de espacio y salto de línea por cuatro saltos de línea
        contenido = re.sub(r'\.\s\n', '\n\n', contenido)
        
        # Cortar el contenido en el siguiente texto especificado
        #contenido = contenido.split(fin_frase)[0]

        # Guardar las modificaciones de nuevo en el archivo TXT
        with open(self.ruta_txt, 'w', encoding='utf-8') as archivo:
            archivo.write(contenido)

    def eliminar_frases_con_saltos(self):
        frases_eliminar = [
            """Users are advised to check the Federal Register 
        and this electronic publication routinely for 
        additional names or other changes to the SDN 
        List.""",
            """References following each SDN indicate the 
        sanctions program pursuant to which the person 
        has been designated or identified:""",

        ]
        # Abrir el archivo y leer el contenido
        with open(self.ruta_txt, 'r', encoding='utf-8') as archivo:
            contenido = archivo.read()
        
        # Procesar cada frase para eliminar
        for frase in frases_eliminar:
            # Preparar la frase para que coincida con saltos de línea en cualquier punto
            frase_preparada = re.escape(frase).replace(r'\ ', r'\s').replace(r'\\n', r'\\s*')
            # Eliminar la frase del contenido usando una expresión regular que considera los saltos de línea
            contenido = re.sub(frase_preparada, '', contenido, flags=re.DOTALL)
        
        # Guardar el contenido modificado de nuevo en el archivo
        with open(self.ruta_txt, 'w', encoding='utf-8') as archivo:
            archivo.write(contenido)

    def puntoycoma(self):
        texto_busqueda = '_________________________________'
        try:
            # Abrir el archivo para lectura
            with open(self.ruta_txt, 'r', encoding='utf-8') as file:
                contenido = file.read()
            
            # Encontrar la segunda coincidencia del texto especificado
            indice = contenido.find(texto_busqueda)
            if indice != -1:
                # Buscar la segunda coincidencia a partir de la primera
                indice = contenido.find(texto_busqueda, indice + 1)
            
            if indice == -1:
                print("No se encontraron suficientes coincidencias del texto.")
                return False
            
            # Reemplazar "; \n" por tres saltos de línea en el resto del archivo desde la segunda coincidencia
            parte_modificar = contenido[indice:]
            parte_modificar = parte_modificar.replace(";  \n", ";\n\n")
            
            
            # Reconstruir el contenido completo con las modificaciones
            nuevo_contenido = contenido[:indice] + parte_modificar
            
            # Abrir el archivo para escritura y guardar los cambios
            with open(self.ruta_txt, 'w', encoding='utf-8') as file:
                file.write(nuevo_contenido)
            
            return True
        except Exception as e:
            print(f"Error al modificar el archivo: {e}")
            return False
    def puntoycomatres(self):
        texto_busqueda = '_________________________________'
        try:
            # Abrir el archivo para lectura
            with open(self.ruta_txt, 'r', encoding='utf-8') as file:
                contenido = file.read()
            
            # Encontrar la segunda coincidencia del texto especificado
            indice = contenido.find(texto_busqueda)
            if indice != -1:
                # Buscar la segunda coincidencia a partir de la primera
                indice = contenido.find(texto_busqueda, indice + 1)
            
            if indice == -1:
                print("No se encontraron suficientes coincidencias del texto.")
                return False
            
            # Reemplazar "; \n" por tres saltos de línea en el resto del archivo desde la segunda coincidencia
            parte_modificar = contenido[indice:]
            parte_modificar = parte_modificar.replace(";   \n", ";\n\n")
            
            
            # Reconstruir el contenido completo con las modificaciones
            nuevo_contenido = contenido[:indice] + parte_modificar
            
            # Abrir el archivo para escritura y guardar los cambios
            with open(self.ruta_txt, 'w', encoding='utf-8') as file:
                file.write(nuevo_contenido)
            
            return True
        except Exception as e:
            print(f"Error al modificar el archivo: {e}")
            return False
    def eliminar_ultima_coincidencia(self):
        texto_busqueda = "Executive Order 13391, 70 FR 71201;"
        try:
            # Abrir el archivo para lectura
            with open(self.ruta_txt, 'r', encoding='utf-8') as file:
                contenido = file.read()
            
            # Buscar la coincidencia del texto especificado
            indice = contenido.find(texto_busqueda)
            
            if indice == -1:
                print("No se encontró la coincidencia del texto.")
                return False
            
            # Eliminar el texto desde la coincidencia hasta el final
            nuevo_contenido = contenido[:indice]
            
            # Abrir el archivo para escritura y guardar los cambios
            with open(self.ruta_txt, 'w', encoding='utf-8') as file:
                file.write(nuevo_contenido)
            
            return True
        except Exception as e:
            print(f"Error al modificar el archivo: {e}")
            return False

    def eliminar_coincidencia_al_principio(self):
        texto_busqueda = ("""ew Federal Register notices 
with regard to Specially Designated Nationals or 
blocked persons may be published at any time.  
Users are advised to check the Federal Register 
and this electronic publication routinely for 
additional names or other changes to the SDN 
List""")
        try:
            # Abrir el archivo para lectura
            with open(self.ruta_txt, 'r', encoding='utf-8') as file:
                contenido = file.read()
            
            # Buscar la coincidencia del texto especificado
            indice = contenido.find(texto_busqueda)
            
            if indice == -1:
                print("No se encontró la coincidencia del texto.")
                return False
            
            # Calcular el punto final de la coincidencia
            final_coincidencia = indice + len(texto_busqueda)
            
            # Eliminar el texto desde el inicio del archivo hasta el final de la coincidencia
            nuevo_contenido = contenido[final_coincidencia:]
            
            # Abrir el archivo para escritura y guardar los cambios
            with open(self.ruta_txt, 'w', encoding='utf-8') as file:
                file.write(nuevo_contenido)
            
            return True
        except Exception as e:
            print(f"Error al modificar el archivo: {e}")
            return False