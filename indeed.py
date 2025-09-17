# indeed.py
# Funciones específicas para Indeed

def buscar_empleos_indeed(driver, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area):
    def guardar_log_rechazo(mensaje, archivo="log_postulaciones_rechazos.txt"):
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(mensaje + "\n")
    from app_escritorio import notificar_postulacion
    # Manejo de credenciales
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from credenciales import guardar_credencial, obtener_credencial
    import tkinter.simpledialog as simpledialog

    usuario = None
    password = None
    cred_path = os.path.join(os.path.dirname(__file__), 'credenciales_guardadas.txt')
    usuario_guardado = None
    password_guardado = None
    if os.path.exists(cred_path):
        with open(cred_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('indeed|'):
                    partes = line.strip().split('|')
                    if len(partes) == 3:
                        usuario_guardado, password_guardado = partes[1], partes[2]
                        break
    if usuario_guardado and password_guardado:
        usuario = usuario_guardado
        password = password_guardado
    else:
        usuario = simpledialog.askstring("Usuario Indeed", "Ingresa tu usuario/email de Indeed:")
        if usuario:
            password = obtener_credencial('indeed', usuario)
            if not password:
                password = simpledialog.askstring("Contraseña Indeed", f"Ingresa la contraseña para {usuario}:", show='*')
                if password:
                    guardar_credencial('indeed', usuario, password)

    # Login automático Indeed
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    import time
    from tkinter import messagebox
    if usuario and password:
        driver.get("https://secure.indeed.com/account/login")
        time.sleep(2)
        try:
            # Paso 1: Escribir email y hacer clic en 'Continuar' si existe
            user_input = None
            for _ in range(10):
                try:
                    user_input = driver.find_element(By.XPATH, "//input[@type='email' or contains(@placeholder, 'Correo') or contains(@placeholder, 'Email') or contains(@placeholder, 'usuario') or contains(@placeholder, 'Usuario')]")
                    break
                except Exception:
                    time.sleep(0.5)
            if user_input:
                user_input.clear()
                user_input.send_keys(usuario)
                time.sleep(0.5)
                # Buscar y hacer clic en 'Continuar' si existe
                continuar_btn = None
                try:
                    continuar_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Continuar') or @type='submit']")
                except Exception:
                    btns = driver.find_elements(By.XPATH, "//button")
                    for b in btns:
                        if 'continuar' in (b.text or '').lower():
                            continuar_btn = b
                            break
                if continuar_btn:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", continuar_btn)
                    time.sleep(0.5)
                    continuar_btn.click()
                    time.sleep(2)
            # Paso 2: Escribir contraseña y hacer clic en login
            pass_input = None
            for _ in range(10):
                try:
                    pass_input = driver.find_element(By.XPATH, "//input[@type='password' or contains(@placeholder, 'Contraseña') or contains(@placeholder, 'Password')]")
                    break
                except Exception:
                    time.sleep(0.5)
            if pass_input:
                pass_input.clear()
                pass_input.send_keys(password)
                time.sleep(0.5)
                # Buscar y hacer clic en el botón o enlace de login
                login_btn = None
                try:
                    login_btn = driver.find_element(By.XPATH, "//a[contains(@class, 'btn-submit') or contains(text(), 'Iniciar sesión') or contains(text(), 'Acceder')] | //button[contains(text(), 'Iniciar sesión') or contains(text(), 'Acceder') or @type='submit']")
                except Exception:
                    btns = driver.find_elements(By.XPATH, "//button|//a")
                    for b in btns:
                        if 'iniciar sesión' in (b.text or '').lower() or 'acceder' in (b.text or '').lower() or 'login' in (b.text or '').lower():
                            login_btn = b
                            break
                if login_btn:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", login_btn)
                    time.sleep(0.5)
                    try:
                        login_btn.click()
                    except Exception:
                        driver.execute_script("arguments[0].click();", login_btn)
                    time.sleep(2)
            else:
                print("[LOGIN] No se encontraron los campos de usuario o contraseña para Indeed.")
        except Exception as e:
            print(f"[LOGIN] Error al intentar iniciar sesión automáticamente en Indeed: {e}")
        # Esperar a que el usuario esté logueado (ver panel personal o nombre)
        for _ in range(10):
            if "panel" in driver.page_source.lower() or "mi cuenta" in driver.page_source.lower() or "cerrar sesión" in driver.page_source.lower():
                break
            time.sleep(1)
        else:
            messagebox.showinfo("Login Indeed", "No se pudo verificar el login automático. Por favor, verifica si iniciaste sesión correctamente.")
    else:
        # Si no hay credenciales, pedir login manual y guardar
        driver.get("https://secure.indeed.com/account/login")
        # Intentar detectar si el usuario ya está logueado automáticamente
        for _ in range(15):
            if "panel" in driver.page_source.lower() or "mi cuenta" in driver.page_source.lower() or "cerrar sesión" in driver.page_source.lower() or "notificaciones" in driver.page_source.lower():
                break
            time.sleep(1)
        else:
            # Si no detecta login, mostrar mensaje manual
            messagebox.showinfo("Iniciar sesión en Indeed", "Por favor, inicia sesión manualmente en Indeed. Cuando termines y veas tu panel personal, haz clic en 'Aceptar'.")
        usuario = simpledialog.askstring("Usuario Indeed", "Ingresa tu usuario/email de Indeed:")
        if usuario:
            password = obtener_credencial('indeed', usuario)
            if not password:
                password = simpledialog.askstring("Contraseña Indeed", f"Ingresa la contraseña para {usuario}:", show='*')
                if password:
                    guardar_credencial('indeed', usuario, password)
    texto_area.insert('end', "\n\nBuscando empleos en Indeed...\n")
    texto_area.update()
    if driver is None:
        raise Exception("El driver de Selenium no fue proporcionado desde la interfaz principal.")
    for palabra in palabras:
        for ciudad in ciudades:
            try:
                driver.get(f"https://co.indeed.com/jobs?q={palabra}&l={ciudad}")
                time.sleep(3)
                ofertas = driver.find_elements(By.CSS_SELECTOR, 'a.tapItem')
                if ofertas:
                    print(f"[INDEED] [{palabra.upper()}] en {ciudad}:")
                    resultados.append(f"\n[INDEED] [{palabra.upper()}] en {ciudad}:")
                    for oferta in ofertas[:max_ofertas]:
                        try:
                            try:
                                titulo = oferta.find_element(By.CSS_SELECTOR, 'h2.jobTitle').text
                            except Exception:
                                titulo = oferta.text
                            enlace = oferta.get_attribute('href')
                            print(f"- {titulo}\n  {enlace}")
                            resultados.append(f"- {titulo}\n  {enlace}")
                            # Intentar postular automáticamente
                            try:
                                driver.execute_script("window.open(arguments[0]);", enlace)
                                driver.switch_to.window(driver.window_handles[-1])
                                time.sleep(3)
                                aplicado = False
                                elementos = driver.find_elements(By.XPATH, "//button | //a | //div | //span")
                                for elem in elementos:
                                    texto_btn = (elem.text or "") + (elem.get_attribute('value') or "")
                                    if any(x in texto_btn.lower() for x in ['aplicar', 'postular', 'solicitar', 'enviar', 'inscribirme', 'inscribirse']):
                                        disabled = elem.get_attribute('disabled')
                                        clase = elem.get_attribute('class') or ''
                                        if (not disabled) and ('disable' not in clase.lower()):
                                            try:
                                                elem.click()
                                                time.sleep(2)
                                                resultados.append("  -> Postulación realizada automáticamente.")
                                                print(f"[POSTULADO] Indeed: {titulo}")
                                                print(f"[MOTIVO] Se postuló porque se encontró y se pudo hacer clic en un elemento con texto 'Aplicar'.")
                                                notificar_postulacion(titulo, "Indeed")
                                                aplicado = True
                                                break
                                            except Exception as e:
                                                resultados.append(f"  -> Error al hacer clic: {e}")
                                                motivo = f"[NO POSTULADO] Indeed: {titulo}\n[MOTIVO] No se pudo hacer clic en el elemento 'Aplicar': {e}"
                                                print(motivo)
                                                guardar_log_rechazo(motivo)
                                if not aplicado:
                                    resultados.append("  -> No se pudo postular automáticamente.")
                                    motivo = f"[NO POSTULADO] Indeed: {titulo}\n[MOTIVO] No se encontró ningún elemento clickeable con texto 'Aplicar' visible en la oferta."
                                    print(motivo)
                                    guardar_log_rechazo(motivo)
                                driver.close()
                                driver.switch_to.window(driver.window_handles[0])
                            except Exception as e:
                                resultados.append(f"  -> Error al abrir/enviar postulación: {e}")
                        except Exception as e:
                            resultados.append(f"  -> Error al intentar postular automáticamente: {e}")
                else:
                    resultados.append(f"\n[INDEED] [{palabra.upper()}] en {ciudad}: No se encontraron resultados.")
            except Exception as e:
                resultados.append(f"\n[INDEED] [{palabra.upper()}] en {ciudad}: Error en la búsqueda: {e}")
    # ...existing code...
