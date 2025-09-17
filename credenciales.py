# credenciales.py
import os
# Manejo seguro de credenciales para portales
def guardar_credencial(portal, usuario, password):
    # Guardar credenciales en un archivo txt local
    ruta = 'credenciales_guardadas.txt'
    line = f'{portal}|{usuario}|{password}\n'
    # Si ya existe, eliminar la línea anterior de ese usuario/portal
    if os.path.exists(ruta):
        with open(ruta, 'r', encoding='utf-8') as f:
            lineas = f.readlines()
        lineas = [l for l in lineas if not (l.startswith(f'{portal}|{usuario}|'))]
    else:
        lineas = []
    lineas.append(line)
    with open(ruta, 'w', encoding='utf-8') as f:
        f.writelines(lineas)

def obtener_credencial(portal, usuario):
    ruta = 'credenciales_guardadas.txt'
    if not os.path.exists(ruta):
        return None
    usuario_normalizado = usuario.strip().lower()
    with open(ruta, 'r', encoding='utf-8') as f:
        for l in f:
            try:
                p, u, pwd = l.strip().split('|', 2)
                if p == portal and u.strip().lower() == usuario_normalizado:
                    return pwd
            except Exception:
                continue
    return None
