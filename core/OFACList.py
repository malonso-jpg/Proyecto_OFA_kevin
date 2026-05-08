#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed May  8 15:17:17 2024

@author: kevin
"""

import re as regex
import os
import pandas as pd

class OFACList:
    def __init__(self, archivo_txt, archivo_salida):
        self.archivo_txt = archivo_txt
        self.archivo_salida = archivo_salida
        self.archivo_resumen_salida = ""
        self.leer_archivo_ofac()
    def leer_archivo_ofac(self):
        # Define las variables fuera del bloque try para asegurarte de que tienen un ámbito adecuado
        str_auxiliar = ""
        ofac_lines = ["uno"]
        contador = 0
        ofac_extraido = ""
        ofac_procesado = ""
        ofac_nueva_linea = ""
        RFC = ""
        CURP = ""
        treasury_text = ""  # Inicializa aquí para asegurarte de que tiene un ámbito más amplio

        try:
            # Intenta abrir el archivo de entrada para leer
            with open(self.archivo_txt, 'r', encoding='UTF-8') as file:
                treasury_text = file.read()
        except Exception as e:
            #print(f"Error al abrir o leer el archivo: {e}")
            return  # Sale de la función si hay un error
        ruta_salida = os.path.dirname(self.archivo_txt)
        self.archivo_resumen_salida = os.path.join(ruta_salida, "ofac_resumen.txt")
        try:
            # Intenta abrir el archivo de salida para escribir
            with open(self.archivo_resumen_salida, 'w', encoding='UTF-8') as ofac_mex:
                # Hacer un split por párrafo y analizar cada párrafo conforme a lo solicitado
                parrafos = treasury_text.split("\n\n")
                
                for ofc in parrafos:
                    if "Mexico" in ofc:
                        ofac_nueva_linea = ofc
                        
                        
                        if regex.match(r'(^.*?(?=\(a\.))', ofac_nueva_linea):
                            resultado = regex.match(r'(^.*?(?=\(a\.))', ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','')
                            ofac_procesado = ofac_procesado.replace("\"",'')
                            #print(ofac_nueva_linea)

                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado
                                
                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        
                        
                        
                        elif regex.search(r'(?<=ini\-)([A-Z\s]+,\s*[A-Z]{1}[a-z]+)',ofac_nueva_linea ):
                            resultado = regex.search(r'(?<=ini\-)([A-Z\s]+,\s*[A-Z]{1}[a-z]+)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','')
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        elif regex.search(r'^.*?(?=S\.\s*C\.\s*D\s*E\sR\.\s*L)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.\s*C\.\s*D\s*E\sR\.\s*L)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r' S.C. DE R.L.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        elif regex.search(r'^.*?(?=S\.\s*A\.\s*D\s*E\sC\.\s*V)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.\s*A\.\s*D\s*E\sC\.\s*V)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r' S.A. DE C.V.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        elif regex.search(r'^.*?(?=S\.\s*\s*D\s*E\sR\.\s*L)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.\s*\s*D\s*E\sR\.\s*L)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r' S. DE R.L. DE C.V.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        elif regex.search(r'^.*?(?=S\.\s*C\.)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.\s*C\.)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r' S.C.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        elif regex.search(r'^.*?(?=S\.\s*P\.\s*R\.\s*D\s*E\sR\.\s*L)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.\s*P\.\s*R\.\s*D\s*E\sR\.\s*L)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r' S.P.R. DE R.L.'
                            ofac_procesado = ofac_procesado.replace("\"",'')
                            
                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        elif regex.search(r'^.*?(?=S\.\s*A\.)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.\s*A\.)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r' S.A.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        elif regex.search(r'^.*?(?=\(n\.)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=\(n\.)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','')
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        elif regex.search(r'^.*?(?=A\.\s*C\.)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=A\.\s*C\.)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r'A.C.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        elif regex.search(r'^.*?(?=S\. DE P\.R\. DE R\.L. DE C\.V)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\. DE P\.R\. DE R\.L. DE C\.V)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r'S. DE P.R. DE R.L. DE C.V.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        elif regex.search(r'^.*?(?=S\.R\.L\. DE C\.V)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=S\.R\.L\. DE C\.V)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r'S.R.L. DE C.V.'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        elif regex.search(r'^.*?(?=SOCIEDAD CIVIL)',ofac_nueva_linea ):
                            resultado = regex.search(r'^.*?(?=SOCIEDAD CIVIL)',ofac_nueva_linea)
                            ofac_extraido = resultado.group()
                            ofac_procesado = ofac_extraido.replace('ini-','') + r'SOCIEDAD CIVIL'
                            ofac_procesado = ofac_procesado.replace("\"",'')

                            #print(ofac_nueva_linea)
                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado

                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado

                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""
                        
                        elif regex.match(r'([A-Za-z\s]+,\s[A-Za-z\s]+),.*?Mexico; DOB', ofac_nueva_linea, regex.DOTALL):
                            
                            resultado = regex.match(r'([A-Za-z\s]+,\s[A-Za-z\s]+),.*?Mexico; DOB', ofac_nueva_linea, regex.DOTALL)
                            if resultado:
                               cadena_coincidencia = resultado.group()  # Obtener la cadena de texto donde hubo coincidencia
                               Strarr = cadena_coincidencia.split(",")  # Ahora puedes usar split correctamente
                               # Asegúrate de manejar correctamente el resultado de Strarr para no obtener otro error.
                               # Por ejemplo, si esperas obtener dos partes, verifica que Strarr realmente las tenga.
                               if len(Strarr) >= 2:
                                  resultado = Strarr[0] + ", " + Strarr[1] # Concatenación correcta de las primeras dos partes
                                  ofac_extraido = resultado
                          
                            ofac_procesado = ofac_extraido.replace(', Mexico; DOB','')
                            ofac_procesado = ofac_procesado.replace("\"",'')
                            ##print(ofac_nueva_linea)

                            rgx_curp = regex.search(r'C(\.\s*U(\.\s*R(\.\s*P)?)?)?\.\s*([A-Z0-9]{18})', ofac_nueva_linea)
                            if rgx_curp:
                                curp = rgx_curp.group()
                                rgx_curp = regex.search(r'([A-Z0-9]{18})', curp)
                                CURP = rgx_curp.group()

                                ofac_procesado = CURP + "|" + ofac_procesado
                                
                            rgx_rfc = regex.search(r'(?<=R\.F.C\.\s)([A-Z0-9]{12,13})',ofac_nueva_linea)
                            if rgx_rfc:
                                RFC = rgx_rfc.group()
                                ofac_procesado = RFC +"|" + ofac_procesado
                            
                            ofac_mex.write(ofac_procesado+"\n")
                            ofac_extraido = ""

                        else:
                            pass
                            #print("No matched")                                                                                                                                   
                            #ofac_mex.write(ofac_nueva_linea)
                            #ofac_mex.write("\n--------separador--------\n")

        except FileNotFoundError:
            print(f"El archivo no fue encontrado en {self.archivo_txt}")
        except Exception as e:
            print(f"Ocurrió un error al leer o escribir el archivo: {e}")

    def generar_csv_ofac(self):
        tres_partes = []
        if not self.archivo_resumen_salida or not os.path.exists(self.archivo_resumen_salida):
            raise FileNotFoundError(f"El archivo de entrada no existe: {self.archivo_resumen_salida}")
        with open(self.archivo_resumen_salida, 'r', encoding='utf-8') as file:
            for linea in file:
                auxiliar = linea.strip()  # Guarda la línea en una variable y elimina espacios en blanco adicionales y saltos de línea
                rfcvacio = ""
                curpvacio = ""
                # Cuenta el número de ocurrencias del signo '|'
                num_ocurrencias = auxiliar.count('|')
                if num_ocurrencias == 0:
                    tres_partes.append({'rfc': rfcvacio,'curp':curpvacio,'nombre_razon_social': auxiliar})
                    # Muestra la línea y el número de ocurrencias
                    #print(f"Línea: {auxiliar}")
                    #print(f"Número de ocurrencias de '|': {num_ocurrencias}")

                if num_ocurrencias == 1:
                    # Divide la cadena en dos partes usando el signo '|'
                    partes = auxiliar.split('|')

                    # Guarda la subcadena izquierda y obtén su longitud
                    izquierda = partes[0]
                    longitud_izquierda = len(izquierda)

                    # Guarda la subcadena derecha
                    razon_social = partes[1] if len(partes) > 1 else ""

                    if(longitud_izquierda >15):
                        tres_partes.append({'rfc': rfcvacio,'curp':izquierda,'nombre_razon_social': razon_social})

                    if(longitud_izquierda < 15):
                        tres_partes.append({'rfc': izquierda,'curp':curpvacio,'nombre_razon_social': razon_social})
        
                if num_ocurrencias == 2:
                    partes = auxiliar.split('|')
                    # Guarda las subcadenas
                    izquierda = partes[0] if len(partes) > 0 else ""
                    centro = partes[1] if len(partes) > 1 else ""
                    razon_social = partes[2] if len(partes) > 2 else ""
                    tres_partes.append({'rfc': izquierda,'curp':centro,'nombre_razon_social': razon_social})
        df = pd.DataFrame(tres_partes)

        df.to_csv(self.archivo_salida, index=False)
