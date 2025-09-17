# Guardar logs de postulación en archivo
def guardar_log_postulacion(mensaje, archivo="log_postulaciones.txt"):
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(mensaje + "\n")
# -*- coding: utf-8 -*-
"""
Módulo principal de la aplicación de escritorio para postulaciones automáticas.
Autor: Camilo Rincón Barrios
Fecha: 2025-08-13
"""

import os
import time
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import openpyxl
from openpyxl.styles import Font

from computrabajo import buscar_empleos_computrabajo
from indeed import buscar_empleos_indeed
from linkedin import buscar_empleos_linkedin
from elempleo import buscar_empleos_elempleo
from utils import extraer_texto_pdf, extraer_palabras_clave, extraer_datos_basicos


import logging

# Variables globales para datos extraídos
palabras = [
    "desarrollador sin experiencia",
    "desarrollador junior",
    "trainee desarrollador",
    "programador sin experiencia",
    "programador junior",
    "desarrollador backend",
]
datos_basicos = {}
texto = ""
ciudades = ["Bogotá", "Medellín", "Cali", "Barranquilla", "Cartagena", "Colombia", "Remoto"]
max_ofertas = 100

# Driver global para Selenium
driver_global = None


logging.basicConfig(filename='log_postulaciones.txt', level=logging.ERROR,
                    format='%(asctime)s %(levelname)s:%(message)s')

def seleccionar_pdf():
    global palabras, datos_basicos, texto
    ruta = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
    if ruta:
        texto = extraer_texto_pdf(ruta)
        palabras = extraer_palabras_clave(texto)
        datos_basicos = extraer_datos_basicos(texto)
        texto_area.delete(1.0, tk.END)
        texto_area.insert(tk.END, f"Palabras clave extraídas:\n{', '.join(palabras)}\n\n")
        texto_area.insert(tk.END, f"Datos extraídos del PDF: {datos_basicos}\n\n")
        texto_area.insert(tk.END, f"Texto extraído:\n{texto}\n\nSelecciona un portal para buscar empleos o usa 'Buscar en todos'.\n")
        # Permitir añadir palabras clave manualmente
        if tk.messagebox.askyesno("Palabras clave adicionales", "¿Quieres añadir palabras clave manualmente?"):
            nuevas = tk.simpledialog.askstring("Palabras clave adicionales", "Escribe palabras clave separadas por coma:")
            if nuevas:
                adicionales = [p.strip() for p in nuevas.split(",") if p.strip()]
                palabras.extend(adicionales)
                texto_area.insert(tk.END, f"\nPalabras clave añadidas manualmente: {', '.join(adicionales)}\n")
        tk.messagebox.showwarning("Advertencia", "Cierra todas las ventanas de Google Chrome antes de continuar.\n\nHaz clic en Aceptar cuando estés listo.")

def ejecutar_postulacion():
    """Ejecuta la postulación automática y maneja errores."""
    try:
        # ...existing code...
        pass  # Aquí va la lógica principal
    except Exception as e:
        logging.error(f"Error en la postulación: {e}")
        # Si quieres mostrar el error al usuario, puedes usar print o una ventana (opcional)
        # print(f"Ocurrió un error: {e}")

def buscar_portal(portal_func, nombre_portal):
    if not palabras or not datos_basicos:
        messagebox.showerror("Error", "Primero selecciona tu hoja de vida PDF.")
        return
    global driver_global
    resultados = []
    texto_area.insert(tk.END, f"\nBuscando empleos en {nombre_portal}...\n")
    if driver_global is None:
        try:
            import os
            os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Oculta logs de TensorFlow
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
            from selenium import webdriver
            chromedriver_path = r"C:\\Users\\camilo9850\\Downloads\\chromedriver-win64\\chromedriver-win64\\chromedriver.exe"
            service = Service(chromedriver_path, log_path=os.devnull)  # Oculta logs de ChromeDriver
            options = Options()
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--log-level=3')  # Oculta logs de Chrome
            options.add_experimental_option('excludeSwitches', ['enable-logging'])
            driver_global = webdriver.Chrome(service=service, options=options)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el navegador Chrome: {e}")
            return
    portal_func(driver_global, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area)
    texto_area.insert(tk.END, f"\n--- Resultados {nombre_portal} ---\n")
    if resultados:
        texto_area.insert(tk.END, "\n".join(resultados))
    else:
        texto_area.insert(tk.END, f"No se encontraron empleos en {nombre_portal} para las palabras clave extraídas.\n")

def exportar_resultados_excel(resultados, nombre_archivo="resultados_empleos.xlsx"):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Resultados"
    ws.append(["Palabra", "Ubicación", "Título", "Enlace"])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    palabra, ubicacion = '', ''
    for linea in resultados:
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
    wb.save(nombre_archivo)

def exportar_resultados_txt(resultados, nombre_archivo="resultados_empleos.txt"):
    with open(nombre_archivo, "w", encoding="utf-8") as f:
        for linea in resultados:
            f.write(linea + "\n")

def buscar_todos():
    if not palabras or not datos_basicos:
        messagebox.showerror("Error", "Primero selecciona tu hoja de vida PDF.")
        return
    global driver_global
    resultados = []
    texto_area.insert(tk.END, "\nBuscando empleos en todos los portales...\n")
    if driver_global is None:
        try:
            import os
            os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'  # Oculta logs de TensorFlow
            from selenium.webdriver.chrome.service import Service
            from selenium.webdriver.chrome.options import Options
            from selenium import webdriver
            chromedriver_path = r"C:\\Users\\camilo9850\\Downloads\\chromedriver-win64\\chromedriver-win64\\chromedriver.exe"
            service = Service(chromedriver_path, log_path=os.devnull)  # Oculta logs de ChromeDriver
            options = Options()
            options.add_argument('--disable-gpu')
            options.add_argument('--disable-software-rasterizer')
            options.add_argument('--log-level=3')  # Oculta logs de Chrome
            options.add_experimental_option('excludeSwitches', ['enable-logging'])
            driver_global = webdriver.Chrome(service=service, options=options)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el navegador Chrome: {e}")
            return
    buscar_empleos_computrabajo(driver_global, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area)
    buscar_empleos_indeed(driver_global, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area)
    buscar_empleos_linkedin(driver_global, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area)
    buscar_empleos_elempleo(driver_global, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area)
    texto_area.insert(tk.END, "\n--- Resultados de búsqueda masiva ---\n")
    if resultados:
        texto_area.insert(tk.END, "\n".join(resultados))
        exportar_resultados_excel(resultados)
        exportar_resultados_txt(resultados)
        texto_area.insert(tk.END, "\n\nLos resultados también se han guardado en los archivos: resultados_empleos.xlsx y resultados_empleos.txt\n")
    else:
        texto_area.insert(tk.END, "No se encontraron empleos para las palabras clave extraídas.\n")

# NOTA: Para que la notificación funcione, cada función de portal debe llamar a esta función cuando se postule exitosamente.

def notificar_postulacion(titulo, portal):
    mensaje = f"Se realizó la postulación automática a: {titulo}\nPortal: {portal}"
    print(mensaje)
    guardar_log_postulacion(mensaje)
    # Notificación automática que se cierra sola
    import tkinter as tk
    notif = tk.Toplevel()
    notif.title("Postulación realizada")
    notif.geometry("350x100")
    notif.resizable(False, False)
    label = tk.Label(notif, text=mensaje, padx=20, pady=20, wraplength=320, justify="left")
    label.pack()
    notif.after(2000, notif.destroy)  # Cierra en 2 segundos
    notif.attributes('-topmost', True)
    notif.update()

def main():
    global texto_area
    root = tk.Tk()
    root.title("Buscador de Empleo Automático")
    root.geometry("950x750")

    texto_area = scrolledtext.ScrolledText(root, width=120, height=35)
    texto_area.pack(padx=10, pady=10)

    frame_botones = tk.Frame(root)
    frame_botones.pack(pady=10)

    boton_pdf = tk.Button(frame_botones, text="Seleccionar Hoja de Vida PDF", command=seleccionar_pdf, width=30)
    boton_pdf.grid(row=0, column=0, padx=5, pady=5)

    boton_computrabajo = tk.Button(frame_botones, text="Buscar en Computrabajo", command=lambda: buscar_portal(buscar_empleos_computrabajo, "Computrabajo"), width=25)
    boton_computrabajo.grid(row=0, column=1, padx=5, pady=5)

    boton_indeed = tk.Button(frame_botones, text="Buscar en Indeed", command=lambda: buscar_portal(buscar_empleos_indeed, "Indeed"), width=25)
    boton_indeed.grid(row=0, column=2, padx=5, pady=5)

    boton_linkedin = tk.Button(frame_botones, text="Buscar en LinkedIn", command=lambda: buscar_portal(buscar_empleos_linkedin, "LinkedIn"), width=25)
    boton_linkedin.grid(row=0, column=3, padx=5, pady=5)

    boton_elempleo = tk.Button(frame_botones, text="Buscar en Elempleo", command=lambda: buscar_portal(buscar_empleos_elempleo, "Elempleo"), width=25)
    boton_elempleo.grid(row=0, column=4, padx=5, pady=5)

    boton_todos = tk.Button(root, text="Buscar en TODOS los portales", command=buscar_todos, width=60, bg="#2e8b57", fg="white", font=("Arial", 12, "bold"))
    boton_todos.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()





#python .\app_escritorio.py







