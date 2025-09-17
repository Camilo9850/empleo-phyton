# utils.py
# Funciones utilitarias (PDF, helpers, etc.)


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
        "ingeniero", "programador", "remoto", "junior", "senior", "medio", "analista", "soporte", "qa", "automatización",
        "cloud", "devops", "soporte técnico", "sistemas", "seguridad", "testing", "calidad", "web", "mobile", "android", "ios",
        "machine learning", "data", "big data", "inteligencia artificial", "ai", "ml", "ciberseguridad", "blockchain", "ventas", "marketing"
    ]
    sinonimos = {
        "laravel": ["php", "backend", "framework", "mvc"],
        "php": ["laravel", "backend", "web", "scripting"],
        "python": ["django", "flask", "automatización", "analista", "ml", "machine learning", "data", "pandas", "numpy", "scipy"],
        "django": ["python", "backend", "web"],
        "flask": ["python", "microservicios", "api"],
        "javascript": ["frontend", "react", "vue", "angular", "web", "node", "es6", "typescript"],
        "typescript": ["javascript", "es6", "web"],
        "react": ["frontend", "javascript", "web", "hooks", "redux"],
        "vue": ["frontend", "javascript", "web", "vuex"],
        "angular": ["frontend", "javascript", "web", "typescript"],
        "node": ["javascript", "backend", "express", "api"],
        "express": ["node", "api", "backend"],
        "mysql": ["sql", "base de datos", "relacional"],
        "postgres": ["sql", "base de datos", "relacional", "postgresql"],
        "sql": ["mysql", "postgres", "base de datos", "query"],
        "mongodb": ["no-sql", "base de datos", "documentos"],
        "git": ["control de versiones", "github", "gitlab", "bitbucket"],
        "docker": ["contenedores", "devops", "cloud"],
        "aws": ["cloud", "amazon", "infraestructura"],
        "azure": ["cloud", "microsoft", "infraestructura"],
        "html": ["css", "web", "frontend", "maquetación"],
        "css": ["html", "web", "frontend", "sass", "less"],
        "sass": ["css", "web", "frontend"],
        "less": ["css", "web", "frontend"],
        "scrum": ["agile", "metodología", "proyectos"],
        "agile": ["scrum", "kanban", "proyectos"],
        "jira": ["agile", "proyectos", "gestión"],
        "backend": ["api", "servidor", "node", "python", "php"],
        "frontend": ["javascript", "html", "css", "react", "vue", "angular"],
        "fullstack": ["frontend", "backend", "developer", "desarrollador"],
        "developer": ["desarrollador", "programador", "ingeniero", "dev", "fullstack"],
        "desarrollador": ["developer", "programador", "ingeniero", "dev", "fullstack"],
        "programador": ["developer", "desarrollador", "ingeniero", "dev", "fullstack"],
        "ingeniero": ["developer", "desarrollador", "programador", "dev", "fullstack"],
        "remoto": ["home office", "teletrabajo", "virtual", "remote", "desde casa"],
        "soporte": ["helpdesk", "mesa de ayuda", "asistencia", "soporte técnico", "técnico"],
        "qa": ["calidad", "testing", "automatización", "aseguramiento", "pruebas"],
        "cloud": ["aws", "azure", "gcp", "cloud computing", "infraestructura"],
        "devops": ["automatización", "cloud", "infraestructura", "ci/cd", "pipelines"],
        "machine learning": ["ml", "inteligencia artificial", "ai", "data", "deep learning", "scikit-learn"],
        "data": ["big data", "machine learning", "ml", "analista", "sql", "etl"],
        "ventas": ["comercial", "ejecutivo de ventas", "negocios", "business"],
        "marketing": ["digital", "publicidad", "comunicación", "seo", "sem"],
        "mobile": ["android", "ios", "app", "react native", "flutter"],
        "android": ["mobile", "java", "kotlin", "app"],
        "ios": ["mobile", "swift", "app"],
        "blockchain": ["crypto", "ethereum", "web3", "solidity"],
        "seguridad": ["ciberseguridad", "security", "pentesting"],
        "testing": ["qa", "pruebas", "automatización"],
        "calidad": ["qa", "testing", "aseguramiento"],
        "web": ["html", "css", "javascript", "frontend", "backend"],
        # Puedes seguir ampliando según tu perfil
    }
    palabras_clave = []
    for clave in posibles_claves:
        if re.search(rf"\b{clave}\b", texto, re.IGNORECASE):
            palabras_clave.append(clave)
            if clave in sinonimos:
                for s in sinonimos[clave]:
                    if s not in palabras_clave:
                        palabras_clave.append(s)
    if not palabras_clave:
        palabras_clave = ["desarrollador", "programador", "remoto"]
    return list(dict.fromkeys(palabras_clave))


def extraer_datos_basicos(texto):
    datos = {}
    email = re.search(r"[\w\.-]+@[\w\.-]+", texto)
    if email:
        datos['email'] = email.group(0)
    telefono = re.search(r"(?<!\d)(3\d{9})(?!\d)", texto)
    if telefono:
        datos['telefono'] = telefono.group(0)
    lineas = texto.split('\n')
    for linea in lineas:
        if len(linea.split()) >= 2 and linea == linea.upper() and not any(char.isdigit() for char in linea):
            datos['nombre'] = linea.title()
            break
    if 'nombre' not in datos and lineas:
        datos['nombre'] = lineas[0].title()
    return datos
