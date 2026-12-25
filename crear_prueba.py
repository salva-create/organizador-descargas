# ============================================================
#  crear_prueba.py: (re)crea las carpetas FALSAS de práctica
#
#  Úsalo cada vez que quieras volver a probar el organizador desde cero:
#      python crear_prueba.py
#
#  Borra y vuelve a crear SOLO  prueba/descargas,  prueba/escuela,  prueba/personal  y  prueba/buzon.
#  Tus carpetas reales NUNCA se tocan aquí.
# ============================================================

from pathlib import Path
import shutil  # shutil = herramientas para copiar, mover y borrar carpetas completas
import os      # os = herramientas del sistema operativo (aquí: cambiar la fecha de un archivo)
import time    # time = para saber la hora actual en segundos

CARPETA_PRUEBA = Path(__file__).parent / "prueba"
DESCARGAS_FALSA = CARPETA_PRUEBA / "descargas"
ESCUELA_FALSA = CARPETA_PRUEBA / "escuela"
PERSONAL_FALSA = CARPETA_PRUEBA / "personal"
BUZON_FALSO = CARPETA_PRUEBA / "buzon"

# Las mismas subcarpetas que tiene tu carpeta de la escuela de verdad
MATERIAS = ["Arte", "Ciencias", "Español", "Historia", "ingles", "Matematicas", "salva", "SALVA TEC"]

# Archivos vacíos: cada uno prueba una regla (ver prueba/ESPERADO.md)
ARCHIVOS = [
    "tarea mate.pdf", "Examen_MATE_parcial.docx", "Química 2.pdf", "practica-fisica.pptx",
    "video ingles presentacion.mp4", "INGLÉS audio.ogg", "ensayo español.docx", "resumen historia.pdf",
    "dibujo arte.png", "tarea mate y ciencias.pdf", "materiales.pdf", "receta tomate.jpg",
    "artesanias.jpg", "salva proyecto.pdf", "nota de voz.ogg", "foto playa.jpeg", "meme.png",
    "video chistoso.mp4", "programa.zip", "instalador.exe", "archivo raro.bin",
    "descargando.pdf.crdownload", "desktop.ini", "~$tarea mate.docx",
    "trabajo compu.docx", "computadora nueva.jpg",
    "actividad en clase.docx", "boleto concierto.pdf", "audio salva.ogg", "foto personal.jpg",
]

# Archivos del buzón falso (lo que guardarías con "Guardar como")
ARCHIVOS_BUZON = ["tarea historia revolucion.docx", "foto del pizarron.jpg", "recien guardado mate.docx"]

# Este se queda con la hora de AHORA, para probar que el modo automático NO lo mueve.
RECIENTE = "recien guardado mate.docx"

# 1. Borrar lo viejo (solo las carpetas falsas)
for carpeta in [DESCARGAS_FALSA, ESCUELA_FALSA, PERSONAL_FALSA, BUZON_FALSO]:
    if carpeta.exists():
        shutil.rmtree(carpeta)  # rmtree = borrar la carpeta con todo lo que tenga adentro

# 2. Crear la Descargas falsa, con una subcarpeta (que el organizador debe ignorar)
(DESCARGAS_FALSA / "una carpeta").mkdir(parents=True)
for nombre in ARCHIVOS:
    (DESCARGAS_FALSA / nombre).touch()  # touch = crear un archivo vacío

# 3. Crear el buzón falso
BUZON_FALSO.mkdir(parents=True)
for nombre in ARCHIVOS_BUZON:
    (BUZON_FALSO / nombre).touch()

# 4. Hacer que todos los archivos parezcan de hace 2 días (menos el RECIENTE).
#    os.utime(archivo, (acceso, modificacion)) cambia sus fechas; se cuentan en segundos.
hace_dos_dias = time.time() - 2 * 24 * 60 * 60   # 2 días × 24 horas × 60 min × 60 seg
for carpeta in [DESCARGAS_FALSA, BUZON_FALSO]:
    for archivo in carpeta.iterdir():
        if archivo.is_file() and archivo.name != RECIENTE:
            os.utime(archivo, (hace_dos_dias, hace_dos_dias))

# 5. Crear la escuela falsa con sus materias
for materia in MATERIAS:
    (ESCUELA_FALSA / materia).mkdir(parents=True)

# 6. La carpeta personal falsa (vacía)
PERSONAL_FALSA.mkdir(parents=True)

# 7. Un archivo que YA existe en la escuela, para probar que no se sobrescribe
(ESCUELA_FALSA / "Matematicas" / "tarea mate.pdf").touch()

print(f"Listo: carpetas de prueba creadas de nuevo ({len(ARCHIVOS)} archivos en la Descargas falsa, "
      f"{len(ARCHIVOS_BUZON)} en el buzón falso).")
