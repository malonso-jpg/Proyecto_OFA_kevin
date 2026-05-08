from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import TimeoutException
from datetime import datetime # permite trabajar con fechas y horas en Python
import requests
class Web:
    def buscar(self, ruta_sdn_xml, ruta_sdn_pdf):
        ruta_descargas = 'tmp/'
        options = webdriver.ChromeOptions()
        prefs = {
            "download.prompt_for_download": False,  # Para desactivar la solicitud de descarga
            "download.directory_upgrade": True,  # Para hacer que el directorio establecido sea la ubicación de descarga predeterminada
            "safebrowsing.enabled": True,  # Para evitar que el archivo se marque como peligroso y se bloquee
            "safebrowsing.disable_download_protection": True,  # Desactiva la protección para descargas
            "profile.default_content_setting_values.automatic_downloads": 1,  # Permite descargas automáticas
            "plugins.always_open_pdf_externally": True,
            "download.default_directory": ruta_descargas 
        }



        options.add_experimental_option("prefs", prefs)


        options.add_argument('--log-level 3')
        #options.add_argument("--headless")  # Ejecutar sin interfaz gráfica
        options.add_argument("--no-sandbox")  # Necesario en entornos de Docker
        options.add_argument("--disable-dev-shm-usage")  # Evitar problemas con el uso compartido de memoria
        options.add_argument("--disable-gpu")  # Deshabilitar GPU (opcional, más útil en entornos sin gráficos)
        options.add_argument("--remote-debugging-port=9222")  # Habilitar la depuración remota
        options.add_argument("--disable-setuid-sandbox")  # Evitar problemas de permisos
        options.add_argument("--window-size=1920x1080")  # Establecer el tamaño de la ventana para evitar problemas de visualización

        driver = webdriver.Chrome(options=options)
        try:
            driver.get("https://sanctionslist.ofac.treas.gov/Home/SdnList")

            # Esperar a que aparezca la fecha de actualización
            wait = WebDriverWait(driver, 25)
            elemento = wait.until(EC.presence_of_element_located(
                (By.XPATH, '/html/body/div/div/main/div/div[4]/div/div/p[2]/i')
            ))

            # Obtener todo el contenido de texto del elemento
            todo_texto = elemento.text

            
            fecha = todo_texto
            # Dividir la frase en palabras usando split()
            palabras = fecha.split()

            # Asegurarse de que la frase tiene al menos una palabra
            if palabras:
                ultima_palabra = palabras[-1]  # Acceder a la última palabra
                # Convertir string a objeto datetime
                fecha_dt = datetime.strptime(ultima_palabra, '%d/%m/%Y')
                # Convertir datetime a date
                fecha_obj= fecha_dt.date()
                # Imprimir la fecha en el nuevo formato
                #print(fecha_obj)  # Output será 2024-07-05
            else:
                ultima_palabra = ""  # O asignar un valor predeterminado si la lista está vacía
            # Localizar el botón de descarga usando XPath y hacer clic
            # Localizar y hacer clic en el botón que abre el PDF
            try:
                xpath = "/html/body/div/div/main/div[2]/div[5]/div/table/tbody/tr[7]/td[4]/a"
                download_element = driver.find_element(By.XPATH, xpath)
                download_url = download_element.get_attribute("href")
                response = requests.get(download_url)
                with open(ruta_sdn_xml, "wb") as f:
                    f.write(response.content)

                xpath2 = '/html/body/div/div/main/div[2]/div[7]/div/table/tbody/tr[1]/td[4]/a'
                download_element = driver.find_element(By.XPATH, xpath2)
                download_url_2 = download_element.get_attribute("href")
                response = requests.get(download_url_2)
                with open(ruta_sdn_pdf, "wb") as f:
                    f.write(response.content)

                return fecha_obj
            
            except Exception as e:
                print(f"error grave al descargar archivos puede significar cambio en estructura de pagina web de la ofac{e} ")
                return False

        except NoSuchElementException:
            print("El elemento no fue encontrado.")
            return False
        except Exception as e:
            print(f"Ocurrió un error: {e}")
            return False