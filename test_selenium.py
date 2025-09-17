
from selenium import webdriver  # Librería principal para controlar el navegador
from selenium.webdriver.common.by import By  # Para seleccionar elementos en la página
from selenium.webdriver.chrome.service import Service  # Para especificar el ejecutable de ChromeDriver
from selenium.webdriver.chrome.options import Options  # Para configurar opciones de Chrome
from selenium.webdriver.support.ui import WebDriverWait  # Para esperar a que elementos estén disponibles
from selenium.webdriver.support import expected_conditions as EC  # Para condiciones de espera
import time  # Para pausas entre acciones

# Extraer texto del PDF de la hoja de vida
import os
from PyPDF2 import PdfReader

def extraer_texto_pdf(ruta_pdf):
	reader = PdfReader(ruta_pdf)
	texto = ""
	for pagina in reader.pages:
		texto += pagina.extract_text() + "\n"
	return texto

if __name__ == "__main__":
	ruta_pdf = os.path.join("pdf", "hoja de vidaCamilo Rincón Barrios.pdf")
	texto = extraer_texto_pdf(ruta_pdf)
	print("Texto extraído de la hoja de vida:\n")
	print(texto)
	# Extraer palabras clave automáticamente del texto del PDF
	import re
	# Lista de palabras clave comunes en tecnología y desarrollo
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
	print("Palabras clave extraídas automáticamente:", palabras_clave)

# Ruta al ejecutable de ChromeDriver
service = Service(r"C:\Users\camilo9850\Downloads\chromedriver-win64\chromedriver-win64\chromedriver.exe")

# Configuración de Chrome para Selenium (perfil limpio, sin GPU, etc.)
options = Options()
user_profile = r"C:\Users\camilo9850\selenium-profile"  # Carpeta donde Chrome guarda la sesión (cookies, login, etc.)
profile_name = "Default"  # Perfil por defecto
options.add_argument(f'--user-data-dir={user_profile}')
options.add_argument(f'--profile-directory={profile_name}')
options.add_argument('--disable-gpu')
options.add_argument('--disable-software-rasterizer')
# options.add_argument('--headless')  # Ejecutar sin abrir ventana (opcional)
driver = webdriver.Chrome(service=service, options=options)



# 1. Iniciar sesión en Computrabajo con Selenium
driver.get("https://www.computrabajo.com.co/")  # Abre la página principal
driver.delete_all_cookies()  # Limpia cookies para evitar errores
wait = WebDriverWait(driver, 20)  # Espera explícita para elementos

# Aceptar cookies si aparece el botón
try:
	cookies_btn = WebDriverWait(driver, 5).until(
		EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Aceptar')]"))
	)
	cookies_btn.click()
	time.sleep(1)
except Exception:
	pass

# Verifica si ya estás logueado buscando tu nombre o perfil
esta_logueado = False
try:
	perfil_btn = wait.until(EC.presence_of_element_located((By.XPATH, "//span[contains(text(), 'CAMILO') or contains(text(), 'Mi cuenta') or contains(text(), 'Perfil') or contains(text(), 'Mi perfil')]")))
	print("Ya estás logueado en Computrabajo.")
	esta_logueado = True
except Exception:
	print("No logueado. Intentando login automático...")
	esta_logueado = False

if not esta_logueado:
	# Si no estás logueado, busca el botón de login y realiza el proceso automáticamente
	login_button = None
	selectors = [
		"span.b_primary_inv[data-login-button-desktopLogin]",
		"a[data-qa='login-desktop']",
		"button[data-qa='login-desktop']",
		"a[href*='login']",
		"button:contains('Iniciar sesión')",
		"span:contains('Iniciar sesión')"
	]
	for selector in selectors:
		try:
			login_button = wait.until(
				EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
			)
			print(f"Botón de login encontrado con selector: {selector}")
			break
		except Exception:
			continue
	if not login_button:
		print("No se pudo encontrar el botón de login. Se asume que ya estás logueado.")
		esta_logueado = True
	else:
		login_button.click()
	email_input = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='email']")))
	email_input.clear()
	email_input.send_keys("camilorincon9850@gmail.com")  # Tu correo de acceso
	continuar_btn = wait.until(EC.element_to_be_clickable((By.ID, "continueWithMailButton")))
	continuar_btn.click()
	password_input = wait.until(EC.presence_of_element_located((By.NAME, "Password")))
	password_input.clear()
	password_input.send_keys("Colombia98")  # Tu contraseña (no recomendable dejarla en texto plano)
	iniciar_btn = wait.until(EC.element_to_be_clickable((By.ID, "btnSubmitPass")))
	iniciar_btn.click()
	time.sleep(3)

# 2. Palabras clave para buscar empleos relacionados con tu perfil/hoja de vida
# La lista palabras_clave ahora se genera automáticamente a partir del PDF

# Lista de ciudades o países para buscar
lugares = [
	"Bogotá",
	"Medellín",
	"Cali",
	"Barranquilla",
	"Cartagena",
	"Colombia",
	"Remoto",
	"México",
	"Argentina",
	"España",
	"Chile",
	"Perú",
	"Ecuador"
]

 # Número de páginas a recorrer por cada búsqueda
paginas = 3  # Puedes aumentar este número
for palabra in palabras_clave:
	for lugar in lugares:
		for pagina in range(1, paginas + 1):
			# Ir a la página principal de Computrabajo
			driver.get("https://www.computrabajo.com.co/")
			time.sleep(2)
			# Buscar el input de búsqueda y enviar la palabra clave
			try:
				search_input = WebDriverWait(driver, 10).until(
					EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder*='Cargo o categoría']"))
				)
				search_input.clear()
				search_input.send_keys(palabra)
				# Buscar el input de lugar y enviar la ciudad/país
				lugar_input = WebDriverWait(driver, 10).until(
					EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder*='Lugar']"))
				)
				lugar_input.clear()
				lugar_input.send_keys(lugar)
				time.sleep(1)
				# Si la búsqueda es remoto, intenta seleccionar el input/remoto si existe
				if "remoto" in palabra.lower() or "remoto" in lugar.lower():
					try:
						remoto_checkbox = driver.find_element(By.XPATH, "//label[contains(.,'Remoto')]/input[@type='checkbox']")
						if not remoto_checkbox.is_selected():
							remoto_checkbox.click()
						print("Filtro 'Remoto' seleccionado.")
						time.sleep(1)
					except Exception:
						print("No se encontró el filtro 'Remoto' como checkbox. Continuando búsqueda normal sin filtro remoto.")
				lugar_input.send_keys("\n")
				time.sleep(3)
			except Exception as e:
				print(f"No se pudo buscar '{palabra}' en '{lugar}' en Computrabajo: {e}")
				continue

			# Encuentra todos los enlaces de ofertas en la página
			ofertas = driver.find_elements(By.XPATH, "//a[contains(@href, '/ofertas-de-trabajo/')]")

		# Guarda los enlaces únicos
		enlaces = []
		for oferta in ofertas:
			href = oferta.get_attribute("href")
			if href and href not in enlaces:
				enlaces.append(href)

		# Procesar hasta 50 enlaces únicos por palabra clave
		if enlaces:
			for enlace in enlaces[:50]:
				driver.get(enlace)
				time.sleep(2)
				aplicar_btn = None
				aplicar_selectors = [
					(By.XPATH, "//button[contains(text(),'Aplicar') or contains(.,'Aplicar') or @data-qa='apply-button']"),
					(By.XPATH, "//span[contains(text(),'Aplicar')]") ,
					(By.XPATH, "//a[contains(text(),'Aplicar')]") ,
					(By.CSS_SELECTOR, "button.b_primary_big"),
					(By.CSS_SELECTOR, "span.b_primary_big"),
					(By.XPATH, "//button[contains(@class, 'b_primary_big')]")
				]
				for by, sel in aplicar_selectors:
					try:
						aplicar_btn = driver.find_element(by, sel)
						driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", aplicar_btn)
						break
					except Exception:
						continue
				if aplicar_btn:
					try:
						aplicar_btn.click()
						print(f"Postulado en: {enlace}")
						# Guardar en CSV
						import csv
						import os
						csv_file = "postulaciones_computrabajo.csv"
						file_exists = os.path.isfile(csv_file)
						with open(csv_file, "a", newline='', encoding="utf-8") as f:
							writer = csv.writer(f)
							if not file_exists:
								writer.writerow(["Palabra clave", "Enlace", "Página", "Estado"])
							# Explicación de la razón de postulación
							razon = []
							oferta_remota = False
							try:
								body_text = driver.page_source.lower()
								if "remoto" in body_text or "remote" in body_text:
									oferta_remota = True
							except Exception:
								pass
							# Aquí el script "lee" tu hoja de vida de forma indirecta:
							# Usa las palabras clave que tú definiste (relacionadas con tu perfil y experiencia)
							# para decidir si postularte automáticamente a una oferta.
							if any(k in palabra.lower() for k in ["junior", "remoto", "remote", "backend", "frontend", "php", "laravel", "developer", "desarrollador"]):
								razon.append("Coincide con perfil/experiencia de hoja de vida")
							if "remoto" in palabra.lower() or oferta_remota:
								razon.append("Trabajo remoto (preferido)")
							if "junior" in palabra.lower():
								razon.append("Nivel junior")
							if not razon:
								razon.append("Palabra clave relevante para mi perfil")
							if oferta_remota:
								print("Oferta detectada como remota: prioridad alta en postulación.")
							print(f"Aplicando a: {enlace}\nRazón: {'; '.join(razon)}")
							writer.writerow([palabra, enlace, pagina, "Postulado", "; ".join(razon)])
						time.sleep(2)
					except Exception as e:
						print(f"No se pudo hacer click en el botón aplicar en: {enlace}")
						# Guardar intento fallido en CSV
						import csv
						import os
						csv_file = "postulaciones_computrabajo.csv"
						file_exists = os.path.isfile(csv_file)
						with open(csv_file, "a", newline='', encoding="utf-8") as f:
							writer = csv.writer(f)
							if not file_exists:
								writer.writerow(["Palabra clave", "Enlace", "Página", "Estado"])
							writer.writerow([palabra, enlace, pagina, "No postulado", "No se pudo aplicar (botón no encontrado o error)"])
				else:
					print(f"No se encontró botón aplicar en: {enlace}")
					# Guardar intento fallido en CSV
					import csv
					import os
					csv_file = "postulaciones_computrabajo.csv"
					file_exists = os.path.isfile(csv_file)
					with open(csv_file, "a", newline='', encoding="utf-8") as f:
						writer = csv.writer(f)
						if not file_exists:
							writer.writerow(["Palabra clave", "Enlace", "Página", "Estado"])
						writer.writerow([palabra, enlace, pagina, "No postulado"])
		else:
			# Si no hay resultados, sugerir alternativa Google Jobs
			alt_url = f"https://www.google.com/search?q={palabra.replace(' ', '+')}+empleo+computrabajo&hl=es"
			print(f"Sin resultados para '{palabra}' en Computrabajo. Alternativa: {alt_url}")
			import csv
			import os
			csv_file = "postulaciones_computrabajo.csv"
			file_exists = os.path.isfile(csv_file)
			with open(csv_file, "a", newline='', encoding="utf-8") as f:
				writer = csv.writer(f)
				if not file_exists:
					writer.writerow(["Palabra clave", "Enlace", "Página", "Estado"])
				writer.writerow([palabra, alt_url, pagina, "Alternativa sugerida", "No se encontraron ofertas para la búsqueda"])

driver.quit()
# --- LinkedIn Job Search Automation ---
from selenium.common.exceptions import TimeoutException
linkedin_email = "camilorincon9850@gmail.com"
linkedin_pass = "Colombia98"
palabras_linkedin = [
	"laravel", "programador junior", "backend developer", "frontend developer", "remoto", "junior developer"
]

# Abrir nueva ventana para LinkedIn
driver = webdriver.Chrome(service=service, options=options)

print("Iniciando LinkedIn...")
driver.get("https://www.linkedin.com/")
import time
from selenium.common.exceptions import TimeoutException
sesion_iniciada = False
try:
	# Esperar hasta 10s a que aparezca la foto de perfil (indicador de sesión iniciada)
	WebDriverWait(driver, 10).until(
		EC.presence_of_element_located((By.XPATH, "//img[contains(@class, 'global-nav__me-photo')]"))
	)
	sesion_iniciada = True
	print("Ya estás logueado en LinkedIn. Continuando...")
except TimeoutException:
	print("No estás logueado en LinkedIn. Por favor, inicia sesión manualmente en la ventana del navegador.")
	input("Cuando termines el login y veas tu foto/perfil arriba a la derecha, presiona Enter aquí para continuar...")
	print("Continuando...")

for palabra in palabras_linkedin:
	try:
		print(f"Buscando '{palabra}' en LinkedIn...")
		driver.get("https://www.linkedin.com/jobs/")
		print("Esperando campo de búsqueda de LinkedIn...")
		search_input = WebDriverWait(driver, 35).until(
			EC.presence_of_element_located((By.CSS_SELECTOR, "input.jobs-search-box__text-input[aria-label*='cargo']"))
		)
		print("Campo de búsqueda encontrado. Enviando palabra clave...")
		search_input.clear()
		search_input.send_keys(palabra)
		search_input.send_keys("\n")
		time.sleep(7)
		print("Buscando enlaces de ofertas...")
		ofertas = driver.find_elements(By.XPATH, "//a[contains(@href, '/jobs/view/')]")
		enlaces = []
		for oferta in ofertas:
			href = oferta.get_attribute("href")
			if href and href not in enlaces:
				enlaces.append(href)
		if enlaces:
			for enlace in enlaces[:50]:
				driver.get(enlace)
				time.sleep(2)
				try:
					easy_apply_btn = driver.find_element(By.XPATH, "//button[contains(@class, 'jobs-apply-button') and (contains(., 'Easy Apply') or contains(., 'Solicitud sencilla'))]")
					easy_apply_btn.click()
					print(f"Postulado en LinkedIn: {enlace}")
					# Guardar en CSV
					import csv
					import os
					csv_file = "postulaciones_computrabajo.csv"
					file_exists = os.path.isfile(csv_file)
					with open(csv_file, "a", newline='', encoding="utf-8") as f:
						writer = csv.writer(f)
						if not file_exists:
							writer.writerow(["Portal", "Palabra clave", "Enlace", "Estado"])
						# Explicación de la razón de postulación
						razon = []
						oferta_remota = False
						try:
							body_text = driver.page_source.lower()
							if "remoto" in body_text or "remote" in body_text:
								oferta_remota = True
						except Exception:
							pass
						# En LinkedIn también se "lee" tu perfil a través de las palabras clave que definen tu experiencia y preferencias.
						if any(k in palabra.lower() for k in ["junior", "remoto", "remote", "backend", "frontend", "php", "laravel", "developer", "desarrollador"]):
							razon.append("Coincide con perfil/experiencia de hoja de vida")
						if "remoto" in palabra.lower() or oferta_remota:
							razon.append("Trabajo remoto (preferido)")
						if "junior" in palabra.lower():
							razon.append("Nivel junior")
						if not razon:
							razon.append("Palabra clave relevante para mi perfil")
						if oferta_remota:
							print("Oferta detectada como remota: prioridad alta en postulación.")
						print(f"Aplicando a: {enlace}\nRazón: {'; '.join(razon)}")
						writer.writerow(["LinkedIn", palabra, enlace, "Postulado", "; ".join(razon)])
					time.sleep(2)
				except Exception:
					print(f"No se pudo postular en LinkedIn: {enlace}")
					# Guardar intento fallido en CSV
					import csv
					import os
					csv_file = "postulaciones_computrabajo.csv"
					file_exists = os.path.isfile(csv_file)
					with open(csv_file, "a", newline='', encoding="utf-8") as f:
						writer = csv.writer(f)
						if not file_exists:
							writer.writerow(["Portal", "Palabra clave", "Enlace", "Estado"])
						writer.writerow(["LinkedIn", palabra, enlace, "No postulado", "No se pudo aplicar (botón no encontrado o error)"])
		else:
			# Si no hay resultados, sugerir alternativa Google Jobs
			alt_url = f"https://www.google.com/search?q={palabra.replace(' ', '+')}+empleo+linkedin&hl=es"
			print(f"Sin resultados para '{palabra}' en LinkedIn. Alternativa: {alt_url}")
			import csv
			import os
			csv_file = "postulaciones_computrabajo.csv"
			file_exists = os.path.isfile(csv_file)
			with open(csv_file, "a", newline='', encoding="utf-8") as f:
				writer = csv.writer(f)
				if not file_exists:
					writer.writerow(["Portal", "Palabra clave", "Enlace", "Estado"])
				writer.writerow(["LinkedIn", palabra, alt_url, "Alternativa sugerida", "No se encontraron ofertas para la búsqueda"])
	except Exception as e:
		print(f"Error buscando '{palabra}' en LinkedIn: {e}")
driver.quit()
# Exportar a Excel (CSV) al final del script
import os
import pandas as pd
csv_file = "postulaciones_computrabajo.csv"
excel_file = "postulaciones_computrabajo_linkedin.xlsx"
if os.path.isfile(csv_file):
	try:
		df = pd.read_csv(csv_file, encoding="utf-8")
		df.to_excel(excel_file, index=False)
		print(f"Archivo Excel generado: {excel_file}")
		print("Columna 'Razón' explica por qué se aplicó a cada oferta según coincidencia con tu hoja de vida y preferencias.")
	except Exception as e:
		print(f"No se pudo exportar a Excel: {e}")
else:
	print("No se encontró el archivo CSV para exportar a Excel.")