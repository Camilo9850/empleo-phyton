# elempleo.py
# Funciones específicas para Elempleo

def buscar_empleos_elempleo(driver, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area):
    def guardar_log_rechazo(mensaje, archivo="log_postulaciones_rechazos.txt"):
        with open(archivo, "a", encoding="utf-8") as f:
            f.write(mensaje + "\n")

    from app_escritorio import notificar_postulacion
    import os
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from credenciales import guardar_credencial, obtener_credencial
    import tkinter.simpledialog as simpledialog
    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys
    import time
    from tkinter import messagebox

    # --- Manejo de credenciales ---
    usuario = None
    password = None
    cred_path = os.path.join(os.path.dirname(__file__), 'credenciales_guardadas.txt')
    usuario_guardado = None
    password_guardado = None
    if os.path.exists(cred_path):
        with open(cred_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('elempleo|'):
                    partes = line.strip().split('|')
                    if len(partes) == 3:
                        usuario_guardado, password_guardado = partes[1], partes[2]
                        break
    if usuario_guardado and password_guardado:
        usuario = usuario_guardado
        password = password_guardado
    else:
        usuario = simpledialog.askstring("Usuario Elempleo", "Ingresa tu usuario/email de Elempleo:")
        if usuario:
            password = obtener_credencial('elempleo', usuario)
            if not password:
                password = simpledialog.askstring("Contraseña Elempleo", f"Ingresa la contraseña para {usuario}:", show='*')
                if password:
                    guardar_credencial('elempleo', usuario, password)

    # --- Login automático ---
    if usuario and password:
        driver.get("https://www.elempleo.com/co/ofertas-empleo")
        time.sleep(2)
        try:
            login_btn = None
            try:
                login_btn = driver.find_element(By.XPATH, "//a[contains(@href, 'login') or contains(text(), 'Iniciar sesión') or contains(text(), 'Acceder') or contains(text(), 'Entrar')]")
            except Exception:
                pass
            if not login_btn:
                posibles = driver.find_elements(By.XPATH, "//a|//button|//span")
                for elem in posibles:
                    if elem.text and ("iniciar sesión" in elem.text.lower() or "acceder" in elem.text.lower() or "entrar" in elem.text.lower()):
                        login_btn = elem
                        break
            if login_btn:
                driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", login_btn)
                time.sleep(0.5)
                login_btn.click()
                time.sleep(2)
            user_input = None
            pass_input = None
            for _ in range(10):
                try:
                    user_input = driver.find_element(By.XPATH, "//input[@type='email' or contains(@placeholder, 'Correo') or contains(@placeholder, 'Email') or contains(@placeholder, 'usuario') or contains(@placeholder, 'Usuario')]")
                    break
                except Exception:
                    time.sleep(0.5)
            for _ in range(10):
                try:
                    pass_input = driver.find_element(By.XPATH, "//input[@type='password' or contains(@placeholder, 'Contraseña') or contains(@placeholder, 'Password')]")
                    break
                except Exception:
                    time.sleep(0.5)
            if user_input and pass_input:
                user_input.clear()
                user_input.send_keys(usuario)
                pass_input.clear()
                pass_input.send_keys(password)
                pass_input.send_keys(Keys.RETURN)
                time.sleep(3)
            else:
                print("[LOGIN] No se encontraron los campos de usuario o contraseña para Elempleo.")
        except Exception as e:
            print(f"[LOGIN] Error al intentar iniciar sesión automáticamente en Elempleo: {e}")
        for _ in range(10):
            if "panel" in driver.page_source.lower() or "mi cuenta" in driver.page_source.lower() or "cerrar sesión" in driver.page_source.lower():
                break
            time.sleep(1)
        else:
            messagebox.showinfo("Login Elempleo", "No se pudo verificar el login automático. Por favor, verifica si iniciaste sesión correctamente.")
    else:
        driver.get("https://www.elempleo.com/co/ofertas-empleo")
        # Intentar detectar si el usuario ya está logueado automáticamente
        for _ in range(15):
            if "panel" in driver.page_source.lower() or "mi cuenta" in driver.page_source.lower() or "cerrar sesión" in driver.page_source.lower() or "notificaciones" in driver.page_source.lower():
                break
            time.sleep(1)
        else:
            # Si no detecta login, mostrar mensaje manual
            mensaje_elempleo = (
                "\n*** ATENCIÓN ***\n"
                "Se ha abierto Elempleo en el navegador.\n"
                "Por favor, inicia sesión manualmente.\n"
                "\nCuando termines de iniciar sesión y veas tu nombre de usuario, haz clic en 'Aceptar' para comenzar la búsqueda en Elempleo."
            )
            messagebox.showinfo("Iniciar sesión en Elempleo", mensaje_elempleo)
            texto_area.insert('end', mensaje_elempleo)
            texto_area.update()
            messagebox.showinfo("Continuar", "Cuando hayas terminado de iniciar sesión en Elempleo, haz clic en 'Aceptar' para comenzar la búsqueda.")
            texto_area.insert('end', "\nIniciando búsqueda masiva en Elempleo...\n")
            texto_area.update()

    for palabra in palabras:
        for ciudad in ciudades:
            try:
                driver.get(f"https://www.elempleo.com/co/ofertas-empleo?buscar={palabra}&ciudad={ciudad}")
                time.sleep(3)
                ofertas = driver.find_elements(By.CSS_SELECTOR, 'a.oferta_link')
                if ofertas:
                    print(f"[ELEMPELO] [{palabra.upper()}] en {ciudad}:")
                    resultados.append(f"\n[ELEMPELO] [{palabra.upper()}] en {ciudad}:")
                    for oferta in ofertas[:max_ofertas]:
                        try:
                            titulo = oferta.text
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
                                            print(f"[POSTULADO] Elempleo: {titulo}")
                                            print(f"[MOTIVO] Se postuló porque se encontró y se pudo hacer clic en un elemento con texto 'Aplicar'.")
                                            notificar_postulacion(titulo, "Elempleo")
                                            aplicado = True
                                            break
                                        except Exception as e:
                                            resultados.append(f"  -> Error al hacer clic: {e}")
                                            motivo = f"[NO POSTULADO] Elempleo: {titulo}\n[MOTIVO] No se pudo hacer clic en el elemento 'Aplicar': {e}"
                                            print(motivo)
                                            guardar_log_rechazo(motivo)
                            if not aplicado:
                                resultados.append("  -> No se pudo postular automáticamente.")
                                motivo = f"[NO POSTULADO] Elempleo: {titulo}\n[MOTIVO] No se encontró ningún elemento clickeable con texto 'Aplicar' visible en la oferta."
                                print(motivo)
                                guardar_log_rechazo(motivo)
                                motivo = f"[NO POSTULADO] Elempleo: {titulo}\n[MOTIVO] No se encontró botón 'Aplicar' visible o no se pudo hacer clic."
                                print(motivo)
                                guardar_log_rechazo(motivo)
                            driver.close()
                            driver.switch_to.window(driver.window_handles[0])
                        except Exception as e:
                            resultados.append(f"  -> Error al abrir/enviar postulación: {e}")
                else:
                    resultados.append(f"\n[ELEMPELO] [{palabra.upper()}] en {ciudad}: No se encontraron resultados.")
            except Exception as e:
                resultados.append(f"\n[ELEMPELO] [{palabra.upper()}] en {ciudad}: Error en la búsqueda: {e}")
