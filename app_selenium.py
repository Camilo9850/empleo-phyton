# Copia exacta de app_escritorio.py para funcionalidad idéntica

import openpyxl
from openpyxl.styles import Font
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import os
from PyPDF2 import PdfReader
import re

def extraer_texto_pdf(ruta_pdf):
    reader = PdfReader(ruta_pdf)
    texto = ""
    for pagina in reader.pages:
        texto += pagina.extract_text() + "\n"
    return texto

def extraer_palabras_clave(texto):
    posibles_claves = [
        "laravel", "php", "python", "django", "flask", "javascript", "typescript", "react", "vue", "angular",
        "node", "express", "mysql", "postgres", "sql", "mongodb", "git", "docker", "aws", "azure", "html", "css",
        "sass", "less", "scrum", "agile", "jira", "backend", "frontend", "fullstack", "developer", "desarrollador",
        "ingeniero", "programador", "remoto", "junior", "senior", "medio", "analista", "soporte", "qa", "automatización"
    ]
    palabras_clave = []
    for clave in posibles_claves:
        if re.search(rf"\b{clave}\b", texto, re.IGNORECASE):
            palabras_clave.append(clave)
    if not palabras_clave:
        palabras_clave = ["desarrollador", "programador", "remoto"]
    return palabras_clave

def extraer_datos_basicos(texto):
    # Intenta extraer nombre, email y teléfono del texto del PDF
    import re
    datos = {}
    # Buscar email
    email = re.search(r"[\w\.-]+@[\w\.-]+", texto)
    if email:
        datos['email'] = email.group(0)
    # Buscar teléfono (colombiano, 10 dígitos)
    telefono = re.search(r"(?<!\d)(3\d{9})(?!\d)", texto)
    if telefono:
        datos['telefono'] = telefono.group(0)
    # Buscar nombre (primera línea o línea con mayúsculas)
    lineas = texto.split('\n')
    for linea in lineas:
        if len(linea.split()) >= 2 and linea == linea.upper() and not any(char.isdigit() for char in linea):
            datos['nombre'] = linea.title()
            break
    if 'nombre' not in datos and lineas:
        datos['nombre'] = lineas[0].title()
    return datos

def seleccionar_pdf():
    ruta = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if ruta:
        try:
            texto = extraer_texto_pdf(ruta)
            palabras = extraer_palabras_clave(texto)
            datos_basicos = extraer_datos_basicos(texto)
            texto_area.delete(1.0, tk.END)
            texto_area.insert(tk.END, f"Palabras clave extraídas:\n{', '.join(palabras)}\n\n")
            texto_area.insert(tk.END, f"Datos extraídos del PDF: {datos_basicos}\n\n")
            texto_area.insert(tk.END, f"Texto extraído:\n{texto}\n\nBuscando empleos en Computrabajo...\n")

            # Configuración Selenium con perfil de usuario
            chromedriver_path = r"C:\\Users\\camilo9850\\Downloads\\chromedriver-win64\\chromedriver-win64\\chromedriver.exe"
            service = Service(chromedriver_path)
            options = Options()
            user_profile = r"C:\\Users\\camilo9850\\AppData\\Local\\Google\\Chrome\\User Data"
            profile_name = "Default"
            options.add_argument(f'--user-data-dir={user_profile}')
            options.add_argument(f'--profile-directory={profile_name}')
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            # options.add_argument('--headless')
            driver = webdriver.Chrome(service=service, options=options)
            driver.get("https://www.computrabajo.com.co/")
            mensaje_inicio = (f"\n*** ATENCIÓN ***\n"
                               f"Se ha abierto Computrabajo en el navegador.\n"
                               f"Por favor, inicia sesión manualmente.\n"
                               f"Cuando hayas terminado, haz clic en 'Aceptar' para continuar con la búsqueda masiva.\n")
            messagebox.showinfo("Iniciar sesión", mensaje_inicio)
            texto_area.insert(tk.END, mensaje_inicio)
            texto_area.update()
            # Esperar confirmación manual del usuario
            messagebox.showinfo("Continuar", "Cuando hayas terminado de iniciar sesión en Computrabajo, haz clic en 'Aceptar' para comenzar la búsqueda masiva.")
            texto_area.insert(tk.END, "\nIniciando búsqueda masiva...\n")

            wait = WebDriverWait(driver, 15)
            resultados = []
            ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena", "Colombia", "Remoto"]
            internacionales = ["México", "Argentina", "España", "Chile", "Perú", "Ecuador"]
            max_ofertas = 5
            for palabra in palabras:
                for ciudad in ciudades:
                    driver.get("https://www.computrabajo.com.co/")
                    time.sleep(2)
                    try:
                        search_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder*='Cargo o categoría']")))
                        search_input.clear()
                        search_input.send_keys(palabra)
                        lugar_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder*='Lugar']")))
                        lugar_input.clear()
                        lugar_input.send_keys(ciudad)
                        lugar_input.send_keys("\n")
                        time.sleep(3)
                        ofertas = driver.find_elements(By.XPATH, "//a[contains(@href, '/ofertas-de-trabajo/') and @data-qa='job-offer-list-title']")
                        if ofertas:
                            resultados.append(f"\n[{palabra.upper()}] en {ciudad}:")
                            for oferta in ofertas[:max_ofertas]:
                                titulo = oferta.text
                                enlace = oferta.get_attribute('href')
                                resultados.append(f"- {titulo}\n  {enlace}")
                                # Intentar aplicar automáticamente a la oferta y rellenar formulario si existe
                                try:
                                    driver.execute_script("window.open(arguments[0]);", enlace)
                                    driver.switch_to.window(driver.window_handles[-1])
                                    time.sleep(3)
                                    # Rellenar formulario si hay campos comunes
                                    try:
                                        if 'nombre' in datos_basicos:
                                            for campo in ["nombre", "name", "full_name", "nombrecompleto"]:
                                                try:
                                                    input_nombre = driver.find_element(By.XPATH, f"//input[contains(translate(@name, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{campo}')]" )
                                                    input_nombre.clear()
                                                    input_nombre.send_keys(datos_basicos['nombre'])
                                                    break
                                                except Exception:
                                                    continue
                                        if 'email' in datos_basicos:
                                            for campo in ["email", "correo"]:
                                                try:
                                                    input_email = driver.find_element(By.XPATH, f"//input[contains(translate(@name, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{campo}')]" )
                                                    input_email.clear()
                                                    input_email.send_keys(datos_basicos['email'])
                                                    break
                                                except Exception:
                                                    continue
                                        if 'telefono' in datos_basicos:
                                            for campo in ["telefono", "celular", "phone"]:
                                                try:
                                                    input_tel = driver.find_element(By.XPATH, f"//input[contains(translate(@name, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{campo}')]" )
                                                    input_tel.clear()
                                                    input_tel.send_keys(datos_basicos['telefono'])
                                                    break
                                                except Exception:
                                                    continue
                                    except Exception:
                                        resultados.append("  -> No se detectaron campos de formulario para rellenar.")
                                    # Buscar botón de postulación
                                    try:
                                        btn_postular = driver.find_element(By.XPATH, "//button[contains(text(),'Postularme') or contains(text(),'Aplicar') or contains(text(),'Postúlate')]")
                                        if btn_postular.is_enabled():
                                            btn_postular.click()
                                            time.sleep(2)
                                            resultados.append("  -> Postulación realizada automáticamente.")
                                        else:
                                            resultados.append("  -> Botón de postulación no habilitado.")
                                    except Exception:
                                        resultados.append("  -> No se encontró botón de postulación.")
                                    driver.close()
                                    driver.switch_to.window(driver.window_handles[0])
                                except Exception:
                                    resultados.append("  -> Error al intentar postular automáticamente.")
                        else:
                            resultados.append(f"\n[{palabra.upper()}] en {ciudad}: No se encontraron resultados.")
                    except Exception as e:
                        resultados.append(f"\n[{palabra.upper()}] en {ciudad}: Error en la búsqueda.")
                # Búsqueda internacional solo remoto
                for pais in internacionales:
                    driver.get("https://www.computrabajo.com/")
                    time.sleep(2)
                    try:
                        search_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder*='Cargo o categoría']")))
                        search_input.clear()
                        search_input.send_keys(palabra)
                        lugar_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder*='Lugar']")))
                        lugar_input.clear()
                        lugar_input.send_keys("Remoto")
                        lugar_input.send_keys("\n")
                        time.sleep(3)
                        ofertas = driver.find_elements(By.XPATH, "//a[contains(@href, '/ofertas-de-trabajo/') and @data-qa='job-offer-list-title']")
                        if ofertas:
                            resultados.append(f"\n[{palabra.upper()}] REMOTO en {pais}:")
                            for oferta in ofertas[:max_ofertas]:
                                titulo = oferta.text
                                enlace = oferta.get_attribute('href')
                                resultados.append(f"- {titulo}\n  {enlace}")
                        else:
                            resultados.append(f"\n[{palabra.upper()}] REMOTO en {pais}: No se encontraron resultados.")
                    except Exception as e:
                        resultados.append(f"\n[{palabra.upper()}] REMOTO en {pais}: Error en la búsqueda.")
            # Guardar resultados en Excel
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Empleos encontrados"
            ws.append(["Palabra clave", "Ubicación", "Título", "Enlace"])
            for cell in ws[1]:
                cell.font = Font(bold=True)
            for linea in resultados:
                # Buscar formato: [PALABRA] en UBICACION: o [PALABRA] REMOTO en PAIS:
                if linea.startswith("\n[") and ":" in linea:
                    actual = linea.strip().replace("[","").replace("]","").split(":")[0]
                    if " REMOTO en " in actual:
                        palabra, resto = actual.split(" REMOTO en ")
                        ubicacion = "Remoto - " + resto
                    elif " en " in actual:
                        palabra, ubicacion = actual.split(" en ")
                    else:
                        palabra, ubicacion = actual, ""
                elif linea.startswith("-"):
                    partes = linea[1:].strip().split("  ")
                    if len(partes) == 2:
                        titulo, enlace = partes
                        ws.append([palabra.strip(), ubicacion.strip(), titulo.strip(), enlace.strip()])
            excel_path = os.path.join(os.getcwd(), "resultados_empleos.xlsx")
            wb.save(excel_path)
            driver.quit()
            texto_area.insert(tk.END, "\n--- Resultados de búsqueda masiva ---\n")
            if resultados:
                texto_area.insert(tk.END, "\n".join(resultados))
            else:
                texto_area.insert(tk.END, "No se encontraron empleos para las palabras clave extraídas.\n")
            texto_area.insert(tk.END, f"\n\nLos resultados también se han guardado en el archivo: {excel_path}\n")
            messagebox.showinfo("Excel generado", f"La búsqueda masiva ha finalizado.\n\nLos resultados se guardaron en:\n{excel_path}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el PDF: {e}")

root = tk.Tk()
root.title("Escáner de Hoja de Vida - Buscador de Empleo")
root.geometry("700x500")

frame = tk.Frame(root)
frame.pack(pady=10)

btn_pdf = tk.Button(frame, text="Seleccionar Hoja de Vida (PDF)", command=seleccionar_pdf)
btn_pdf.pack()

texto_area = scrolledtext.ScrolledText(root, width=80, height=25)
texto_area.pack(padx=10, pady=10)

root.mainloop()
