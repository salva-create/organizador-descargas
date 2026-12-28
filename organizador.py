# ============================================================
#  Organizador automático de Descargas
#  Paso V1: listo para que OTRO programa (la ventana) use sus reglas
#
#  Se puede usar de dos formas:
#   1. Desde la terminal (como siempre): python organizador.py ...
#   2. Desde otro programa de Python:    import organizador
#                                        organizador.configurar(prueba=True)
#                                        resultados = organizador.organizar()
#
#  Cómo usarlo (desde la carpeta del proyecto):
#     python organizador.py                         -> simulacro: solo dice qué haría
#     python organizador.py --de-verdad             -> organiza de verdad
#     python organizador.py --deshacer              -> dice qué regresaría
#     python organizador.py --deshacer --de-verdad  -> deshace la última vez, de verdad
#     python organizador.py --automatico            -> lo que usa el Programador de tareas
#     python organizador.py --ayuda                 -> muestra esta ayuda
#  Agrega --prueba a cualquiera para usar las carpetas FALSAS de práctica.
# ============================================================

# "import" trae herramientas que ya vienen con Python.
# pathlib     -> para trabajar con carpetas y archivos
# unicodedata -> sabe todo sobre las letras: cuáles llevan acento, cuáles son tildes, etc.
# shutil      -> para mover archivos
# datetime    -> para saber la fecha y la hora
# sys         -> para leer las opciones que escribes al correr el programa (--de-verdad, etc.)
# subprocess  -> para correr OTRO programa desde Python (aquí: PowerShell, para el aviso)
# base64      -> para "empacar" un texto de forma que viaje sin problemas de comillas o acentos
# escape      -> para que caracteres como & o < no rompan el texto del aviso
from pathlib import Path
import unicodedata
import shutil
from datetime import datetime
import sys
import subprocess
import base64
from xml.sax.saxutils import escape


# ===================== CONFIGURACIÓN =====================
# Las variables en MAYÚSCULAS son "constantes": valores que no cambian mientras corre el programa.

# Tus carpetas REALES.
# Path.home() = tu carpeta de usuario (por ejemplo C:\Users\TuNombre), sea quien sea quien lo use.
# El próximo semestre solo cambias aquí el nombre de la carpeta de la escuela.
# Si alguien más usa este programa, solo tiene que cambiar estas 4 rutas a las suyas.
DESCARGAS_REAL = Path.home() / "Downloads"
ESCUELA_REAL = Path.home() / "Documents" / "SALVA TEC" / "Salva tec 2 ( tercer semestre)"
PERSONAL_REAL = Path.home() / "OneDrive" / "Documents" / "personal"
# El buzón: guarda aquí lo que sea con "Guardar como" y el programa lo acomoda después.
BUZON_REAL = Path.home() / "Documents" / "Por acomodar"

# En modo automático, solo se acomodan los archivos que NO se han tocado en estos minutos,
# para no mover algo en lo que todavía estás trabajando.
MINUTOS_DE_ESPERA = 60

# En modo automático, ¿mostrar una notificación de Windows cuando acomode algo?
MOSTRAR_AVISOS = True

# Path(__file__).parent = "la carpeta donde está guardado este programa"
CARPETA_PROYECTO = Path(__file__).parent

# MATERIAS: carpeta de la escuela -> palabras clave que la activan.
# Puedes escribir las palabras con o sin acentos, en mayúsculas o minúsculas: da igual,
# el programa las limpia antes de comparar.
MATERIAS = {
    "Matematicas": ["mate", "mates", "matematicas"],
    "Ciencias":    ["ciencias", "química", "física", "biología"],
    "Español":     ["español"],
    "Historia":    ["historia"],
    "ingles":      ["inglés", "english"],
    "Arte":        ["arte"],
    # Esta carpeta todavía no existe en tu escuela: el programa la crea con el primer archivo.
    "Computacion": ["compu", "computacion"],
}

# Carpeta (dentro de la escuela) para lo que es de la escuela pero no se sabe de qué materia:
#   - archivos que coinciden con 2 materias o más (por ejemplo "tarea mate y ciencias.pdf")
#   - documentos con palabras de escuela pero sin materia (por ejemplo "actividad en clase.docx")
CARPETA_SIN_MATERIA = "Sin materia"

# Si el nombre tiene alguna de estas palabras (y ninguna materia), va a tu carpeta PERSONAL,
# sea del tipo que sea.
PALABRAS_PERSONALES = ["salva", "personal", "mio"]

# Palabras que hacen pensar que un documento es de la escuela, aunque no diga la materia.
PALABRAS_DE_ESCUELA = [
    "actividad", "tarea", "examen", "parcial", "proyecto", "ensayo",
    "análisis", "resumen", "práctica", "trabajo", "reporte", "investigación",
]

# Qué tipos cuentan como "documento" para las reglas 3 y 4 (ver decidir_destino).
TIPOS_DOCUMENTO = ["Documentos"]

# Estos símbolos cuentan como separación entre palabras (igual que un espacio):
SEPARADORES = ["_", "-", ".", ",", "(", ")"]

# TIPOS: carpeta (dentro de Descargas) -> extensiones que van ahí.
TIPOS = {
    "Imagenes":     [".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic"],
    "Documentos":   [".pdf", ".docx", ".doc", ".xlsx", ".xls", ".pptx", ".txt", ".csv"],
    "Audio":        [".ogg", ".mp3", ".m4a", ".wav"],
    "Videos":       [".mp4", ".mov", ".avi", ".mkv"],
    "Comprimidos":  [".zip", ".rar", ".7z"],
    "Instaladores": [".exe", ".msi"],
}
# Si una extensión no está en ninguna lista, el archivo va a esta carpeta:
TIPO_DESCONOCIDO = "Otros"

# Descargas a medias: NO se tocan, porque si se mueven la descarga se rompe.
EXTENSIONES_IGNORAR = [".crdownload", ".part", ".tmp"]

# Archivos de Windows que NUNCA se tocan (se comparan en minúsculas).
# desktop.ini le dice a Windows que la carpeta se llama "Descargas" y qué ícono lleva.
ARCHIVOS_DEL_SISTEMA = ["desktop.ini", "thumbs.db"]
# =========================================================


# ===================== MODO (se escoge al correr) =====================
AYUDA = """
Cómo usarlo:
  python organizador.py                         -> simulacro: solo dice qué haría
  python organizador.py --de-verdad             -> organiza de verdad
  python organizador.py --deshacer              -> dice qué regresaría
  python organizador.py --deshacer --de-verdad  -> deshace la última vez, de verdad
  python organizador.py --automatico            -> organiza de verdad, sin tocar lo que usaste
                                                   en la última hora, y escribe en bitacora.txt
Agrega --prueba a cualquiera para usar las carpetas FALSAS de práctica.
"""
# Las comillas triples (""") permiten escribir un texto de varios renglones.

OPCIONES_VALIDAS = ["--de-verdad", "--deshacer", "--prueba", "--ayuda", "--automatico"]


def configurar(prueba=False, simulacro=True, automatico=False):
    """Escoge con qué carpetas se trabaja y en qué modo. La usan main() y la ventana.

    Los valores después del = son los que se usan si no dices nada ("valores por defecto"):
    lo más seguro es carpetas reales pero en SIMULACRO, sin mover nada.
    """
    # global = "voy a cambiar estas variables de AFUERA de la función" (las demás funciones las leen).
    global CARPETA_DESCARGAS, CARPETA_ESCUELA, CARPETA_PERSONAL, CARPETA_BUZON
    global ARCHIVO_REGISTRO, ARCHIVO_BITACORA, EXTRA, MODO_SIMULACRO, AUTOMATICO

    MODO_SIMULACRO = simulacro
    AUTOMATICO = automatico

    if prueba:
        CARPETA_DESCARGAS = CARPETA_PROYECTO / "prueba" / "descargas"
        CARPETA_ESCUELA = CARPETA_PROYECTO / "prueba" / "escuela"
        CARPETA_PERSONAL = CARPETA_PROYECTO / "prueba" / "personal"
        CARPETA_BUZON = CARPETA_PROYECTO / "prueba" / "buzon"
        # Un registro y una bitácora aparte, para que practicar nunca se revuelva con lo real.
        ARCHIVO_REGISTRO = CARPETA_PROYECTO / "registro_prueba.txt"
        ARCHIVO_BITACORA = CARPETA_PROYECTO / "bitacora_prueba.txt"
        EXTRA = " --prueba"   # para que los consejos que imprime el programa incluyan --prueba
    else:
        CARPETA_DESCARGAS = DESCARGAS_REAL
        CARPETA_ESCUELA = ESCUELA_REAL
        CARPETA_PERSONAL = PERSONAL_REAL
        CARPETA_BUZON = BUZON_REAL
        ARCHIVO_REGISTRO = CARPETA_PROYECTO / "registro.txt"
        ARCHIVO_BITACORA = CARPETA_PROYECTO / "bitacora.txt"
        EXTRA = ""


# Al abrir el archivo se usa lo más seguro. Así, si otro programa hace "import organizador",
# las variables ya existen y nada se mueve hasta que alguien lo pida.
configurar()
# =========================================================


# ===================== FUNCIONES =====================
# Cada función hace UNA sola cosa y tiene un nombre que dice cuál.
# Así el programa se lee casi como en español, y si algo falla sabes dónde buscar.

def limpiar(texto):
    """Pasa el texto a minúsculas y le quita los acentos: 'Química' -> 'quimica'."""
    texto = texto.lower()

    # NFD "desarma" cada letra con acento en dos pedazos: la letra + su acento.
    #   "í" -> "i" + "´"      "ñ" -> "n" + "~"
    desarmado = unicodedata.normalize("NFD", texto)

    # Juntamos solo las letras y tiramos los acentos sueltos ("Mn" = un acento suelto).
    sin_acentos = ""
    for letra in desarmado:
        if unicodedata.category(letra) != "Mn":
            sin_acentos = sin_acentos + letra
    return sin_acentos


def palabras_del_nombre(nombre):
    """Parte un nombre en palabras limpias: 'Examen_MATE_parcial' -> ['examen', 'mate', 'parcial']."""
    texto = limpiar(nombre)
    for separador in SEPARADORES:
        texto = texto.replace(separador, " ")
    return texto.split()


def buscar_materia(archivo):
    """Dice de qué materia es el archivo, 'Sin materia' si hay empate, o None si no es de ninguna."""
    # .stem es el nombre SIN la extensión: "tarea mate.pdf" -> "tarea mate"
    palabras = palabras_del_nombre(archivo.stem)

    materias_encontradas = []
    for materia, claves in MATERIAS.items():
        for clave in claves:
            # "palabras" es una LISTA de palabras completas: "mate" no está en ["materiales"].
            if limpiar(clave) in palabras:
                materias_encontradas.append(materia)
                break  # esta materia ya se encontró: no revisamos sus otras claves

    if len(materias_encontradas) == 0:
        # None significa "nada" (en JavaScript era null)
        return None
    elif len(materias_encontradas) == 1:
        return materias_encontradas[0]
    else:
        return CARPETA_SIN_MATERIA


def buscar_tipo(archivo):
    """Dice el tipo del archivo según su extensión: 'Imagenes', 'Audio'... u 'Otros'."""
    extension = archivo.suffix.lower()
    for carpeta, extensiones in TIPOS.items():
        if extension in extensiones:
            # return sale de la función EN ESE MOMENTO, así que ya no hace falta break.
            return carpeta
    # Si el for terminó sin encontrar nada, llegamos hasta aquí:
    return TIPO_DESCONOCIDO


def tiene_alguna(palabras, claves):
    """¿Está alguna de las claves entre las palabras del nombre? Devuelve True o False."""
    for clave in claves:
        if limpiar(clave) in palabras:
            return True
    return False


def decidir_destino(archivo):
    """Junta las reglas y devuelve la CARPETA a donde debe ir el archivo.

    Las reglas se revisan EN ORDEN, de arriba hacia abajo: la primera que se cumple, gana.
    """
    # Regla 1: dice una materia (o dos: empate) -> a la escuela
    materia = buscar_materia(archivo)
    if materia is not None:
        return CARPETA_ESCUELA / materia

    palabras = palabras_del_nombre(archivo.stem)

    # Regla 2: dice "salva", "personal" o "mio" -> a tu carpeta personal (sea del tipo que sea)
    if tiene_alguna(palabras, PALABRAS_PERSONALES):
        return CARPETA_PERSONAL

    tipo = buscar_tipo(archivo)

    if tipo in TIPOS_DOCUMENTO:
        # Regla 3: documento con palabras de escuela -> escuela/Sin materia
        if tiene_alguna(palabras, PALABRAS_DE_ESCUELA):
            return CARPETA_ESCUELA / CARPETA_SIN_MATERIA
        # Regla 4: documento sin nada de escuela -> a tu carpeta personal
        return CARPETA_PERSONAL

    # Regla 5: fotos, audios, videos, etc. sin materia -> se quedan en Descargas, por tipo
    return CARPETA_DESCARGAS / tipo


def nombre_libre(carpeta, archivo):
    """Da una ruta que NO exista todavía: 'tarea mate.pdf', y si ya existe, 'tarea mate (2).pdf', etc."""
    candidato = carpeta / archivo.name
    numero = 2

    # while = "MIENTRAS esto sea cierto, repite". Aquí: mientras ya exista un archivo
    # con ese nombre, inventa otro nombre con el siguiente número.
    while candidato.exists():
        candidato = carpeta / f"{archivo.stem} ({numero}){archivo.suffix}"
        numero += 1

    return candidato


def mover(archivo, carpeta_destino):
    """Mueve el archivo a la carpeta (la crea si no existe) y devuelve a dónde quedó."""
    # mkdir = crear carpeta.
    #   parents=True  -> si faltan carpetas de arriba, también las crea
    #   exist_ok=True -> si la carpeta ya existe, no pasa nada (no marca error)
    carpeta_destino.mkdir(parents=True, exist_ok=True)

    ruta_final = nombre_libre(carpeta_destino, archivo)
    shutil.move(archivo, ruta_final)
    return ruta_final


def anotar(corrida, origen, destino):
    """Agrega un renglón al registro: cuándo, de dónde y a dónde se movió un archivo."""
    # open() abre un archivo de texto. La "a" significa "append": escribir AL FINAL,
    # sin borrar lo que ya tenía. encoding="utf-8" es para que los acentos y la ñ se guarden bien.
    # "with" cierra el archivo solito cuando termina el bloque (aunque algo falle).
    with open(ARCHIVO_REGISTRO, "a", encoding="utf-8") as registro:
        # \t es un TABULADOR: lo usamos para separar las 3 partes del renglón,
        # porque los nombres de archivo pueden tener espacios, pero nunca tabuladores.
        # \n es "salto de línea": cada movimiento queda en su propio renglón.
        registro.write(f"{corrida}\t{origen}\t{destino}\n")


def minutos_desde_que_se_toco(archivo):
    """¿Hace cuántos minutos se guardó (modificó) este archivo por última vez?"""
    # .stat() da información del archivo; .st_mtime es la hora de su último cambio,
    # contada en SEGUNDOS desde el 1 de enero de 1970 (así cuentan el tiempo las computadoras).
    ultimo_cambio = archivo.stat().st_mtime
    ahora = datetime.now().timestamp()   # la hora de ahorita, contada igual
    return (ahora - ultimo_cambio) / 60  # segundos -> minutos


# Python no sabe mostrar notificaciones de Windows por sí solo, pero PowerShell sí.
# Este es el "guion" de PowerShell que muestra el aviso; __TITULO__ y __MENSAJE__ se
# reemplazan por el texto de verdad antes de correrlo.
GUION_AVISO = """
[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
[Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
$xml = New-Object Windows.Data.Xml.Dom.XmlDocument
$xml.LoadXml('<toast><visual><binding template="ToastGeneric"><text>__TITULO__</text><text>__MENSAJE__</text></binding></visual></toast>')
$aviso = [Windows.UI.Notifications.ToastNotification]::new($xml)
$app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show($aviso)
"""


def avisar(titulo, mensaje):
    """Muestra una notificación de Windows (la cajita que sale abajo a la derecha)."""
    # escape() cambia los símbolos peligrosos por códigos seguros: & -> &amp;  ' -> &apos;
    # Si no lo hiciéramos, un archivo llamado "Ana & Luis.pdf" rompería el aviso.
    seguros = {"'": "&apos;", '"': "&quot;"}
    guion = GUION_AVISO.replace("__TITULO__", escape(titulo, seguros))
    guion = guion.replace("__MENSAJE__", escape(mensaje, seguros))

    # PowerShell acepta el guion "empacado" en base64: así no hay líos con comillas ni acentos.
    empacado = base64.b64encode(guion.encode("utf-16-le")).decode("ascii")

    try:
        # subprocess.run() corre otro programa y espera a que termine.
        # CREATE_NO_WINDOW = que no se asome ninguna ventana negra.
        subprocess.run(
            ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", empacado],
            creationflags=subprocess.CREATE_NO_WINDOW,
            timeout=30,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        # Si el aviso falla, no pasa nada grave: los archivos ya se acomodaron.
        print("  (no pude mostrar el aviso:", error, ")")


def juntar_archivos(carpeta):
    """Devuelve la lista de archivos que sí se pueden organizar (sin carpetas ni descargas a medias)."""
    archivos = []
    for cosa in carpeta.iterdir():
        extension = cosa.suffix.lower()
        if not cosa.is_file():
            print("  (me salto la carpeta:", cosa.name + ")")
        elif extension in EXTENSIONES_IGNORAR:
            print("  (me salto la descarga a medias:", cosa.name + ")")
        elif cosa.name.lower() in ARCHIVOS_DEL_SISTEMA:
            # Ni lo mencionamos: es de Windows y siempre está ahí.
            pass  # pass = "no hagas nada" (Python no deja un bloque vacío, así que se usa esto)
        elif cosa.name.startswith("~$"):
            # Word y Excel crean "~$tarea.docx" mientras tienes abierto "tarea.docx".
            print("  (me salto el archivo temporal de Office:", cosa.name + ")")
        elif AUTOMATICO and minutos_desde_que_se_toco(cosa) < MINUTOS_DE_ESPERA:
            # Solo en automático: si lo usaste hace poco, quizá sigues trabajando en él.
            # Se acomoda en la siguiente corrida (por ejemplo, la de las 7 am).
            print(f"  (me salto, lo usaste hace menos de {MINUTOS_DE_ESPERA} min:", cosa.name + ")")
        else:
            archivos.append(cosa)
    return archivos


def organizar():
    """Acomoda los archivos de Descargas y anota cada movimiento en el registro.

    Devuelve una LISTA DE DICCIONARIOS, uno por archivo (como un arreglo de objetos en JavaScript):
      {"archivo": "tarea mate.pdf", "donde": "escuela/Matematicas", "grupo": "escuela", "estado": "movido",
       "ruta": "C:/.../Matematicas/tarea mate.pdf"}
    "grupo" es "escuela", "personal" o "tipo".  "estado" es "simulacro", "movido" o "error".
    "ruta" es dónde está el archivo AHORITA (antes de moverlo, o ya movido): la ventana la usa para abrirlo.
    """
    # La fecha y hora de AHORA, como texto: "2026-12-24 18:30:05".
    # Todos los archivos que se muevan en esta vuelta llevan la misma "corrida",
    # así el deshacer sabe cuáles se movieron juntos.
    corrida = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if MODO_SIMULACRO:
        print("=== MODO SIMULACRO: no se mueve nada, solo te digo qué haría ===")
    else:
        print("=== MOVIENDO ARCHIVOS DE VERDAD ===")
    print()
    print("Descargas:", CARPETA_DESCARGAS)
    print("Escuela:  ", CARPETA_ESCUELA)
    print("Personal: ", CARPETA_PERSONAL)
    print("Buzón:    ", CARPETA_BUZON)
    print()

    # Revisamos DOS carpetas (Descargas y el buzón) y juntamos sus archivos en una sola lista.
    archivos = []
    for carpeta in [CARPETA_DESCARGAS, CARPETA_BUZON]:
        archivos = archivos + juntar_archivos(carpeta)   # + junta las dos listas
    print()

    # Contadores para el resumen final
    a_la_escuela = 0
    a_personal = 0
    por_tipo = 0
    errores = 0
    movidos = []   # nombres de lo que sí se movió, para el aviso
    resultados = []   # lo que se devuelve al final: un diccionario por archivo

    for archivo in archivos:
        destino = decidir_destino(archivo)

        # Para que se lea corto, mostramos "escuela/Matematicas", "personal" o "descargas/Audio"
        # en vez de la ruta larguísima completa.
        if destino == CARPETA_PERSONAL:
            donde = "personal"
            grupo = "personal"
        elif destino.parent == CARPETA_ESCUELA:
            donde = f"escuela/{destino.name}"
            grupo = "escuela"
        else:
            donde = f"descargas/{destino.name}"
            grupo = "tipo"

        # El diccionario de este archivo. El "estado" lo cambiamos abajo según lo que pase.
        resultado = {"archivo": archivo.name, "donde": donde, "grupo": grupo, "estado": "simulacro",
                     "ruta": str(archivo)}   # str() = la ruta como texto
        resultados.append(resultado)

        if MODO_SIMULACRO:
            print(f"  Movería {archivo.name:32} ->  {donde}")
        else:
            # try / except = "INTENTA esto, y SI FALLA, en vez de tronar todo el programa, haz esto otro".
            # Puede fallar, por ejemplo, si el archivo está abierto en otro programa.
            try:
                ruta_final = mover(archivo, destino)
            except OSError as error:
                print(f"  ERROR   {archivo.name:32} no se pudo mover ({error})")
                errores += 1
                resultado["estado"] = "error"   # así se cambia un valor de un diccionario
                continue  # este no se movió: no lo anotamos ni lo contamos

            anotar(corrida, archivo, ruta_final)
            print(f"  Movido  {archivo.name:32} ->  {donde}/{ruta_final.name}")
            movidos.append(f"{archivo.name} -> {donde}")   # para el aviso
            resultado["estado"] = "movido"
            resultado["nombre_final"] = ruta_final.name   # por si quedó como "tarea mate (2).pdf"
            resultado["ruta"] = str(ruta_final)            # ahora el archivo vive aquí

        if grupo == "personal":
            a_personal += 1
        elif grupo == "escuela":
            a_la_escuela += 1   # += 1 es "súmale uno" (igual que en JavaScript)
        else:
            por_tipo += 1

    print()
    print(f"Resumen: {len(archivos)} archivos -> {a_la_escuela} a la escuela, {a_personal} a personal, "
          f"{por_tipo} ordenados por tipo.")
    if errores > 0:
        print(f"         {errores} no se pudieron mover (¿estaban abiertos?). Ciérralos y vuelve a correrlo.")

    if MODO_SIMULACRO and len(archivos) > 0:
        print()
        print("Esto fue solo un SIMULACRO. Si todo se ve bien, muévelos de verdad con:")
        print(f"    python organizador.py --de-verdad{EXTRA}")

    # El aviso: solo en automático, y solo si pasó algo (para no molestarte por nada).
    if AUTOMATICO and MOSTRAR_AVISOS and (len(movidos) > 0 or errores > 0):
        titulo = f"Organizador: acomodé {len(movidos)} archivo(s)"
        # [:3] = solo los primeros 3, para que el aviso no sea larguísimo.
        # "\n".join(lista) junta los textos de la lista, uno por renglón.
        mensaje = "\n".join(movidos[:3])
        if len(movidos) > 3:
            mensaje += f"\n...y {len(movidos) - 3} más (ver bitacora.txt)"
        if errores > 0:
            mensaje += f"\n{errores} no se pudieron mover (¿estaban abiertos?)"
        avisar(titulo, mensaje)
        print("  (mostré un aviso en Windows)")

    return resultados


def deshacer():
    """Regresa a su lugar los archivos de la ÚLTIMA corrida del registro.

    Devuelve una lista de diccionarios, uno por archivo:
      {"archivo": "tarea mate.pdf", "donde": "descargas", "estado": "regresado", "ruta": "C:/.../tarea mate.pdf"}
    "estado" es "simulacro", "regresado", "error" o "no encontrado". Si no hay nada que deshacer: [].
    "ruta" es dónde está el archivo AHORITA.
    """
    if not ARCHIVO_REGISTRO.exists():
        print("No hay registro todavía: no hay nada que deshacer.")
        return []  # [] = lista vacía: "no hice nada"

    # "r" = read (leer). .read() trae todo el texto y .splitlines() lo parte en renglones.
    with open(ARCHIVO_REGISTRO, "r", encoding="utf-8") as registro:
        renglones = registro.read().splitlines()

    if len(renglones) == 0:
        print("El registro está vacío: no hay nada que deshacer.")
        return []

    # [-1] = el ÚLTIMO elemento de la lista (los negativos cuentan desde el final).
    # .split("\t") parte el renglón en sus 3 partes, y [0] es la primera: la corrida.
    ultima_corrida = renglones[-1].split("\t")[0]

    # Separamos los renglones en dos montones: los de la última corrida y todos los demás.
    de_la_ultima = []
    los_demas = []
    for renglon in renglones:
        if renglon.split("\t")[0] == ultima_corrida:
            de_la_ultima.append(renglon)
        else:
            los_demas.append(renglon)

    if MODO_SIMULACRO:
        print(f"=== MODO SIMULACRO: esto es lo que se regresaría (corrida del {ultima_corrida}) ===")
    else:
        print(f"=== DESHACIENDO la corrida del {ultima_corrida} ===")
    print()

    regresados = 0
    resultados = []   # lo que se devuelve al final: un diccionario por archivo
    # Los que no se puedan regresar ahorita (por ejemplo, si están abiertos) se quedan
    # en el registro, para intentarlo otra vez la próxima.
    pendientes = []
    # reversed() recorre la lista AL REVÉS: deshacemos del último movimiento al primero.
    for renglon in reversed(de_la_ultima):
        # Si una lista tiene 3 cosas, puedes "desempacarla" en 3 variables de un jalón:
        corrida, origen, destino = renglon.split("\t")
        origen = Path(origen)    # el texto lo volvemos ruta otra vez
        destino = Path(destino)

        resultado = {"archivo": destino.name, "donde": origen.parent.name, "estado": "simulacro",
                     "ruta": str(destino)}
        resultados.append(resultado)

        if not destino.exists():
            # Puede pasar si tú ya moviste o borraste ese archivo a mano.
            print(f"  (no encontré {destino.name}: quizá lo moviste o lo borraste; me lo salto)")
            resultado["estado"] = "no encontrado"
            continue  # continue = "sáltate al siguiente renglón del for"

        if MODO_SIMULACRO:
            print(f"  Regresaría {destino.name:32} ->  {origen.parent.name}/{origen.name}")
        else:
            # Por si mientras tanto llegó otro archivo con el mismo nombre: nunca sobrescribir.
            ruta_final = nombre_libre(origen.parent, origen)
            try:
                shutil.move(destino, ruta_final)
            except OSError as error:
                print(f"  ERROR      {destino.name:32} no se pudo regresar ({error})")
                pendientes.append(renglon)
                resultado["estado"] = "error"
                continue
            print(f"  Regresado  {destino.name:32} ->  {ruta_final.parent.name}/{ruta_final.name}")
            resultado["estado"] = "regresado"
            resultado["ruta"] = str(ruta_final)
        regresados += 1

    if not MODO_SIMULACRO:
        # Reescribimos el registro SIN la corrida que acabamos de deshacer
        # (menos los pendientes, que se quedan para la próxima).
        # "w" = write: BORRA lo que tenía el archivo y escribe desde cero.
        # Así, si vuelves a deshacer, se deshace la corrida de antes, y así sucesivamente.
        with open(ARCHIVO_REGISTRO, "w", encoding="utf-8") as registro:
            for renglon in los_demas + pendientes:   # + junta dos listas en una
                registro.write(renglon + "\n")

    print()
    print(f"Resumen: {regresados} archivos regresados a su lugar.")
    if len(pendientes) > 0:
        print(f"         {len(pendientes)} no se pudieron regresar (¿estaban abiertos?). Ciérralos y vuelve a deshacer.")

    if MODO_SIMULACRO and regresados > 0:
        print()
        print("Esto fue solo un SIMULACRO. Para regresarlos de verdad:")
        print(f"    python organizador.py --deshacer --de-verdad{EXTRA}")

    return resultados


def carpetas_que_faltan():
    """Devuelve la lista de carpetas que NO existen (si todo está bien, la lista viene vacía).

    Revisión de seguridad: si una carpeta no existe (por ejemplo, el semestre que viene
    tu carpeta se llama distinto), mejor PARAR antes de mover nada.
    Si no paráramos, mkdir crearía una carpeta de la escuela nueva y vacía por error.
    """
    faltan = []
    for carpeta in [CARPETA_DESCARGAS, CARPETA_ESCUELA, CARPETA_PERSONAL, CARPETA_BUZON]:
        if not carpeta.is_dir():
            faltan.append(carpeta)
    return faltan


def main():
    """El programa de la TERMINAL: lee las opciones que escribiste y escoge qué hacer."""
    # sys.argv es una LISTA con lo que escribiste en la terminal:
    #   python organizador.py --deshacer --prueba
    #   sys.argv = ["organizador.py", "--deshacer", "--prueba"]
    # [1:] = "desde el segundo hasta el final" (el primero es el nombre del programa y no nos sirve).
    argumentos = sys.argv[1:]
    automatico = "--automatico" in argumentos

    # Por seguridad, el simulacro es lo normal: para mover hay que PEDIRLO con --de-verdad
    # (el modo automático también mueve de verdad: para eso existe).
    # "or" = "o": basta con que UNA de las dos cosas sea cierta.
    configurar(
        prueba="--prueba" in argumentos,
        simulacro=not ("--de-verdad" in argumentos or automatico),
        automatico=automatico,
    )

    # --- Modo automático: lo primero de todo ---
    # Cuando lo corre el Programador de tareas no hay ventana, así que lo que el programa "imprime"
    # no lo vería nadie (y con pythonw hasta daría error). Por eso, ANTES de cualquier print,
    # cambiamos la "salida" del programa: en vez de la pantalla, un archivo de texto (la bitácora).
    if automatico:
        # sys.stdout = a dónde van los print.  sys.stderr = a dónde van los mensajes de error.
        # "a" = agregar al final, para que se junte la historia de todas las veces que corre.
        bitacora = open(ARCHIVO_BITACORA, "a", encoding="utf-8")
        sys.stdout = bitacora
        sys.stderr = bitacora
        print()
        print("#" * 70)   # "#" * 70 = el símbolo # repetido 70 veces: una rayita para separar
        print("Corrida automática:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    for argumento in argumentos:
        if argumento not in OPCIONES_VALIDAS:
            # Si escribes mal una opción (por ejemplo --deverdad), es mejor PARAR que adivinar.
            print(f'No conozco la opción "{argumento}".')
            print(AYUDA)
            sys.exit(1)  # sys.exit() termina el programa aquí mismo (1 = "terminó con error")

    if "--ayuda" in argumentos:
        print(AYUDA)
        sys.exit(0)  # 0 = "terminó bien"

    if automatico and "--deshacer" in argumentos:
        print("--automatico solo sirve para organizar, no para deshacer.")
        sys.exit(1)

    if "--deshacer" in argumentos:
        deshacer()
    else:
        faltan = carpetas_que_faltan()
        if len(faltan) > 0:
            for carpeta in faltan:
                print("No encuentro esta carpeta:", carpeta)
            print("Revisa el nombre en la CONFIGURACIÓN de organizador.py.")
            sys.exit(1)
        organizar()
# =========================================================


# Aquí arranca todo... pero SOLO si corriste ESTE archivo.
# Python le pone a cada archivo una variable escondida, __name__:
#   - si lo corres tú (python organizador.py), __name__ vale "__main__"
#   - si otro programa hace "import organizador", __name__ vale "organizador"
# Así, la ventana puede usar las reglas sin que el programa arranque solo y mueva cosas.
if __name__ == "__main__":
    main()
