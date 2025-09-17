# computrabajo.py
# Funciones específicas para Computrabajo

def buscar_empleos_computrabajo(driver, palabras, ciudades, datos_basicos, resultados, max_ofertas, texto_area):
    import time
    from app_escritorio import notificar_postulacion
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.by import By
    from tkinter import messagebox

    # Inicio de sesión manual
    driver.get("https://co.computrabajo.com/")
    mensaje_inicio = (f"\n*** ATENCIÓN ***\n"
                       f"Se ha abierto Computrabajo en el navegador.\n"
                       f"Por favor, inicia sesión manualmente.\n"
                       f"\nNO continúes hasta que veas tu nombre de usuario o panel personal.\n"
                       f"Cuando termines de iniciar sesión, haz clic en 'Aceptar' para continuar con la búsqueda masiva.")
    while True:
        resp = messagebox.askyesno("Confirmar inicio de sesión", mensaje_inicio + "\n\n¿Ya iniciaste sesión correctamente en Computrabajo?")
        if resp:
            break
    texto_area.insert('end', "\nIniciando búsqueda masiva en Computrabajo...\n")
    wait = WebDriverWait(driver, 15)
    for palabra in palabras:
        for ciudad in ciudades:
            driver.get("https://co.computrabajo.com/")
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
                articulos = driver.find_elements(By.CSS_SELECTOR, "article.box_offer")
                if articulos:
                    print(f"[COMPUTRABAJO] [{palabra.upper()}] en {ciudad}:")
                    resultados.append(f"\n[COMPUTRABAJO] [{palabra.upper()}] en {ciudad}:")
                    for articulo in articulos[:max_ofertas]:
                        try:
                            # Click en la oferta para mostrar el panel derecho
                            driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", articulo)
                            articulo.click()
                            time.sleep(2)
                            # Extraer título y empresa
                            try:
                                titulo = articulo.find_element(By.CSS_SELECTOR, ".title_offer").text.strip()
                            except:
                                titulo = ""
                            try:
                                empresa = articulo.find_element(By.CSS_SELECTOR, ".e1s3i4e80").text.strip()
                            except:
                                empresa = ""
                            # Buscar botón 'Aplicar' en el panel derecho
                            aplicar_btn = None
                            try:
                                aplicar_btn = driver.find_element(By.XPATH, "//span[contains(@class,'b_primary') and contains(text(),'Aplicar')] | //button[contains(@class,'b_primary') and contains(text(),'Aplicar')]")
                            except:
                                aplicar_btn = None
                            # Verificar si ya se aplicó
                            ya_aplicado = False
                            try:
                                ya_aplicado = driver.find_element(By.XPATH, "//*[contains(text(),'Ya aplicaste a esta oferta')]")
                            except:
                                ya_aplicado = False
                            if aplicar_btn and aplicar_btn.is_displayed() and aplicar_btn.is_enabled() and not ya_aplicado:
                                try:
                                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", aplicar_btn)
                                    aplicar_btn.click()
                                    time.sleep(2)
                                    resultados.append(f"- {titulo} | {empresa} -> Postulación realizada automáticamente.")
                                    print(f"[POSTULADO] Computrabajo: {titulo}")
                                    notificar_postulacion(titulo, "Computrabajo")
                                except Exception as e:
                                    resultados.append(f"- {titulo} | {empresa} -> Error al hacer clic en 'Aplicar': {e}")
                                    print(f"[NO POSTULADO] {titulo}: {e}")
                            else:
                                if ya_aplicado:
                                    resultados.append(f"- {titulo} | {empresa} -> Ya aplicaste a esta oferta.")
                                else:
                                    resultados.append(f"- {titulo} | {empresa} -> No se encontró botón 'Aplicar'.")
                        except Exception as e:
                            resultados.append(f"- Error procesando oferta: {e}")
                else:
                    resultados.append(f"\n[COMPUTRABAJO] [{palabra.upper()}] en {ciudad}: No se encontraron resultados.")
            except Exception as e:
                resultados.append(f"\n[COMPUTRABAJO] [{palabra.upper()}] en {ciudad}: Error en la búsqueda: {e}")
