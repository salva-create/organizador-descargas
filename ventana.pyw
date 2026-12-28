# ============================================================
#  ventana.pyw — La ventana del organizador
#  (.pyw = un programa de Python CON VENTANA: se abre con pythonw, que no enseña la terminal negra)
#  Paso V3: el botón "Ver qué haría" ya llena la tabla con el simulacro
#           + tu idea: doble clic en un archivo lo abre; clic derecho, su carpeta
#  Paso V4: el botón "Acomodar ahora" mueve de verdad
#  Paso V5: el botón "Deshacer la última vez", con su "¿Seguro?"
#  Paso V6: "Ver bitácora", "Abrir mi escuela" y la línea de "Última vez"
#  Paso V7: ya usa tus carpetas REALES (y --prueba para practicar con las falsas)
#  Paso V8: se abre con doble clic desde el acceso directo del Escritorio
#
#  Cómo abrirla:
#     doble clic en "Organizador (ventana)" del Escritorio   -> con tus carpetas de verdad
#  o desde la carpeta del proyecto (así ves los mensajes y errores en la terminal):
#     python ventana.pyw            -> con tus carpetas de verdad
#     python ventana.pyw --prueba   -> con las carpetas falsas de práctica
# ============================================================

import os                 # os.startfile = abrir un archivo con su programa (como darle doble clic en Windows)
import subprocess         # para abrir el explorador de Windows en la carpeta de un archivo
from pathlib import Path
from datetime import datetime, timedelta   # fechas, y "cuánto tiempo" (timedelta = una diferencia de tiempo)
import tkinter as tk
from tkinter import ttk   # ttk = botones, tablas y textos con el estilo moderno de Windows
from tkinter import messagebox   # los cuadritos de "¿Seguro?", "Listo" o "Error"
import traceback          # para escribir los detalles de un error en la terminal
import sys                # para leer si la abriste con --prueba

import organizador        # ¡tu propio archivo! Gracias al paso V1, importarlo no mueve nada.


# ===================== CONFIGURACIÓN =====================
# Lo normal: tus carpetas REALES. Si la abres con "python ventana.py --prueba", usa las FALSAS.
# Así se cambia sin tocar el código (igual que en organizador.py).
USAR_PRUEBA = "--prueba" in sys.argv

organizador.configurar(prueba=USAR_PRUEBA)

# Estos archivos son PROGRAMAS: abrirlos = instalarlos o correrlos. Por seguridad, con doble clic
# NO se abren: la ventana solo te enseña en qué carpeta están, y tú decides.
NO_ABRIR = [".exe", ".msi", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".jar", ".lnk", ".scr"]
# =========================================================


# Cada renglón de la tabla tiene un nombre interno (por ejemplo "I001") que le pone tkinter.
# Este diccionario recuerda la RUTA del archivo de cada renglón: {"I001": Path(".../tarea mate.pdf"), ...}
# Así, cuando le das doble clic a un renglón, sabemos qué archivo abrir.
rutas = {}


# ===================== AYUDANTES =====================
def contar_grupos(resultados):
    """Cuenta cuántos archivos van a cada grupo: {"escuela": 3, "personal": 1, "tipo": 2}."""
    cuantos = {"escuela": 0, "personal": 0, "tipo": 0}
    for resultado in resultados:
        cuantos[resultado["grupo"]] += 1   # al grupo de este archivo, súmale uno
    return cuantos


def llenar_tabla(resultados, mensaje_si_no_hay):
    """Borra lo que tenía la tabla y pone un renglón por cada archivo de la lista."""
    # get_children() da TODOS los renglones; el * los "desempaca" para borrarlos de un jalón.
    tabla.delete(*tabla.get_children())
    rutas.clear()   # .clear() vacía el diccionario: los renglones viejos ya no existen

    if len(resultados) == 0:
        tabla.insert("", "end", values=(mensaje_si_no_hay, ""), tags=("gris",))
        return

    for resultado in resultados:
        donde = resultado["donde"]
        # .get("grupo", "tipo") = el grupo, o "tipo" si el diccionario no trae grupo.
        color = resultado.get("grupo", "tipo")

        if resultado["estado"] == "error":
            donde = "⚠️ no se pudo mover (¿está abierto?)"
            color = "error"
        elif resultado.get("nombre_final", resultado["archivo"]) != resultado["archivo"]:
            # Ya había uno con el mismo nombre, así que se guardó como "tarea mate (2).pdf"
            donde = f"{donde}   (se llama {resultado['nombre_final']})"

        # values = lo que va en cada columna, en el mismo orden que columns=("archivo", "donde").
        # tags = el color del renglón (ver tag_configure más abajo).
        # insert() devuelve el nombre interno del renglón nuevo, y lo guardamos junto con su ruta.
        renglon = tabla.insert("", "end", values=(resultado["archivo"], donde), tags=(color,))
        rutas[renglon] = Path(resultado["ruta"])


def ocupado(si_o_no):
    """Apaga los botones (y pone el cursor de "espérame") mientras se mueven archivos, y los vuelve a prender.

    Así, si le das dos clics rápidos, no se corre dos veces al mismo tiempo.
    """
    for boton in [boton_ver, boton_acomodar, boton_deshacer, boton_bitacora, boton_escuela]:
        if si_o_no:
            boton.state(["disabled"])    # apagado: gris y no responde
        else:
            boton.state(["!disabled"])   # el ! significa "NO": "no apagado" = prendido
    ventana.config(cursor="watch" if si_o_no else "")   # "watch" = el circulito de cargando
    # update() = "dibuja los cambios AHORITA". Si no, Windows no los enseñaría hasta que terminara todo.
    ventana.update()


def revisar_carpetas():
    """Si falta alguna carpeta, lo dice en el resumen y devuelve False. Si todo está bien, True."""
    faltan = organizador.carpetas_que_faltan()
    if len(faltan) > 0:
        # .name = solo el nombre de la carpeta, sin toda la ruta larga
        nombres = ", ".join(carpeta.name for carpeta in faltan)
        resumen.config(text=f"⚠️ No encuentro esta(s) carpeta(s): {nombres}. Revisa la configuración.")
        return False
    return True
# =========================================================


# ===================== LO QUE HACEN LOS BOTONES =====================
def ver_que_haria():
    """Botón 👀: corre el SIMULACRO y enseña en la tabla a dónde iría cada archivo."""
    # Siempre simulacro=True: este botón NUNCA mueve nada, aunque antes se haya usado otro botón.
    organizador.configurar(prueba=USAR_PRUEBA, simulacro=True)
    if not revisar_carpetas():
        return

    resultados = organizador.organizar()   # ¡tus mismas reglas de siempre!
    llenar_tabla(resultados, "(no hay nada que acomodar 🎉)")

    cuantos = contar_grupos(resultados)
    resumen.config(text=f"👀 Simulacro: {len(resultados)} archivo(s) → {cuantos['escuela']} a la escuela, "
                        f"{cuantos['personal']} a personal, {cuantos['tipo']} por tipo. No se movió nada.")


def acomodar_ahora():
    """Botón ✅: mueve los archivos DE VERDAD (y todo queda en el registro, para poder deshacer)."""
    organizador.configurar(prueba=USAR_PRUEBA, simulacro=False)
    if not revisar_carpetas():
        return

    ocupado(True)
    # try / finally = "INTENTA esto, y pase lo que pase (aunque falle), al final haz esto otro".
    # Así los botones SIEMPRE se vuelven a prender, aunque algo truene a la mitad.
    try:
        resultados = organizador.organizar()
    finally:
        ocupado(False)
        # Por seguridad, regresamos al simulacro: nada más se mueve si lo vuelves a pedir.
        organizador.configurar(prueba=USAR_PRUEBA, simulacro=True)

    llenar_tabla(resultados, "(no había nada que acomodar 🎉)")

    # Una "lista por comprensión": [esto for cada cosa in lista if condición]
    # Es una forma corta de hacer un for que va llenando una lista nueva.
    movidos = [r for r in resultados if r["estado"] == "movido"]
    errores = [r for r in resultados if r["estado"] == "error"]
    cuantos = contar_grupos(movidos)

    texto = (f"✅ Acomodé {len(movidos)} archivo(s) → {cuantos['escuela']} a la escuela, "
             f"{cuantos['personal']} a personal, {cuantos['tipo']} por tipo.")
    if len(errores) > 0:
        texto += f"  ⚠️ {len(errores)} no se pudieron mover: ciérralos y vuelve a intentarlo."
    resumen.config(text=texto)
    actualizar_estado()


def deshacer_ultima():
    """Botón ↩️: regresa a su lugar los archivos de la última vez que se acomodó. Primero pregunta."""
    # 1. Primero un SIMULACRO del deshacer, para saber qué se regresaría (sin mover nada).
    organizador.configurar(prueba=USAR_PRUEBA, simulacro=True)
    plan = organizador.deshacer()
    se_pueden = [r for r in plan if r["estado"] == "simulacro"]   # los que sí siguen donde los dejó

    if len(se_pueden) == 0:
        # showinfo = un cuadrito con un mensaje y un botón "Aceptar".
        messagebox.showinfo("Deshacer", "No hay nada que deshacer. 🙂", parent=ventana)
        resumen.config(text="↩️ No había nada que deshacer.")
        return

    # 2. La pregunta. askyesno devuelve True si le das "Sí" y False si le das "No".
    #    default="no" = si solo presionas Enter, se escoge "No" (lo más seguro).
    ejemplos = "\n".join("   • " + r["archivo"] for r in se_pueden[:5])
    if len(se_pueden) > 5:
        ejemplos += f"\n   …y {len(se_pueden) - 5} más"
    seguro = messagebox.askyesno(
        "¿Seguro?",
        f"Voy a regresar {len(se_pueden)} archivo(s) a donde estaban antes de la última vez:\n\n"
        f"{ejemplos}\n\n¿Lo hago?",
        icon="warning", default="no", parent=ventana,
    )
    if not seguro:
        resumen.config(text="↩️ Ok, no deshice nada.")
        return

    # 3. Ahora sí, de verdad (igual que en "Acomodar": botones apagados y try/finally).
    organizador.configurar(prueba=USAR_PRUEBA, simulacro=False)
    ocupado(True)
    try:
        resultados = organizador.deshacer()
    finally:
        ocupado(False)
        organizador.configurar(prueba=USAR_PRUEBA, simulacro=True)

    # 4. A la tabla. Cambiamos un poquito los datos para que se lea bonito.
    for r in resultados:
        if r["estado"] == "regresado":
            r["donde"] = f"↩️ regresó a {r['donde']}"
        elif r["estado"] == "no encontrado":
            r["donde"] = "(ya no estaba ahí: quizá lo moviste tú)"
            r["grupo"] = "gris"
    llenar_tabla(resultados, "(no había nada que deshacer)")

    regresados = [r for r in resultados if r["estado"] == "regresado"]
    errores = [r for r in resultados if r["estado"] == "error"]
    texto = f"↩️ Regresé {len(regresados)} archivo(s) a su lugar."
    if len(errores) > 0:
        texto += f"  ⚠️ {len(errores)} no se pudieron regresar: ciérralos y vuelve a darle a Deshacer."
    resumen.config(text=texto)
    actualizar_estado()


def mostrar_error(tipo, error, detalles):
    """Si algo truena dentro de un botón, en vez de que no pase nada, sale un cuadrito de error.

    tkinter llama a esta función sola (ver report_callback_exception más abajo).
    """
    traceback.print_exception(tipo, error, detalles)   # los detalles técnicos, para la terminal
    ocupado(False)   # por si truena a la mitad, que los botones no se queden apagados
    organizador.configurar(prueba=USAR_PRUEBA, simulacro=True)
    messagebox.showerror("Algo salió mal",
                         f"Algo falló y no pude terminar:\n\n{error}\n\n"
                         "Tus archivos están a salvo: lo que sí se movió quedó en el registro.",
                         parent=ventana)


def ver_bitacora():
    """Botón 📄: abre la bitácora (lo que hicieron las corridas automáticas) en el Bloc de notas."""
    bitacora = organizador.ARCHIVO_BITACORA
    if not bitacora.exists():
        messagebox.showinfo("Bitácora", "Todavía no hay bitácora: se escribe cuando el organizador "
                            "corre solo (a las 7 am y a las 11 pm).", parent=ventana)
        return
    os.startfile(bitacora)   # un .txt se abre con su programa: el Bloc de notas
    resumen.config(text=f"📄 Abrí {bitacora.name}. Lo más nuevo está hasta abajo.")


def abrir_escuela():
    """Botón 🏫: abre tu carpeta de la escuela en el explorador de Windows."""
    escuela = organizador.CARPETA_ESCUELA
    if not escuela.is_dir():
        messagebox.showwarning("Abrir mi escuela", f"No encuentro tu carpeta de la escuela:\n\n{escuela}",
                               parent=ventana)
        return
    os.startfile(escuela)    # una carpeta se "abre" con el explorador
    resumen.config(text=f"🏫 Abrí {escuela.name}")
# =========================================================


# ===================== LA LÍNEA DE "ÚLTIMA VEZ" =====================
def fecha_bonita(fecha):
    """Convierte una fecha en algo fácil de leer: 'hoy 11:33 am', 'ayer 11:00 pm' o '25/12 7:00 am'."""
    # % es el "residuo" de una división: 13 % 12 = 1, 12 % 12 = 0.
    # "or 12" = si salió 0 (medianoche o mediodía), mejor que diga 12.
    hora = fecha.hour % 12 or 12
    am_pm = "am" if fecha.hour < 12 else "pm"   # un if de una sola línea
    reloj = f"{hora}:{fecha.minute:02d} {am_pm}"  # :02d = con dos dígitos, 5 -> 05

    hoy = datetime.now().date()   # .date() = solo el día, sin la hora
    if fecha.date() == hoy:
        return f"hoy {reloj}"
    if fecha.date() == hoy - timedelta(days=1):   # hoy menos un día = ayer
        return f"ayer {reloj}"
    return f"{fecha.day}/{fecha.month} {reloj}"


def ultima_corrida_automatica():
    """Lee la bitácora y dice cuándo fue la última corrida automática y cuántos archivos tenía."""
    bitacora = organizador.ARCHIVO_BITACORA
    if not bitacora.exists():
        return "todavía no ha corrido sola"

    renglones = bitacora.read_text(encoding="utf-8").splitlines()
    fecha = None
    cuantos = None
    # Recorremos TODA la bitácora; cada vez que encontramos una corrida, la recordamos.
    # Al final, nos quedamos con la última que encontramos.
    for renglon in renglones:
        if renglon.startswith("Corrida automática:"):
            texto = renglon.replace("Corrida automática:", "").strip()   # .strip() quita espacios de los lados
            # strptime = "string parse time": convierte un TEXTO en una fecha de verdad.
            fecha = datetime.strptime(texto, "%Y-%m-%d %H:%M:%S")
            cuantos = None   # corrida nueva: todavía no sabemos cuántos tuvo
        elif renglon.startswith("Resumen:") and fecha is not None:
            # "Resumen: 3 archivos -> ..."  ->  .split() lo parte en palabras  ->  la [1] es el número
            cuantos = renglon.split()[1]

    if fecha is None:
        return "todavía no ha corrido sola"
    if cuantos is None:
        # Empezó pero no llegó al resumen: se cortó (por ejemplo, si la compu se durmió) o hubo un error.
        return f"{fecha_bonita(fecha)} (no terminó: revisa la bitácora)"
    return f"{fecha_bonita(fecha)} ({cuantos} archivo(s))"


def ultimo_movimiento():
    """Lee el registro y dice cuándo fue la última vez que se movió algo, y cuántos archivos."""
    registro = organizador.ARCHIVO_REGISTRO
    if not registro.exists():
        return "nunca"
    renglones = registro.read_text(encoding="utf-8").splitlines()
    if len(renglones) == 0:
        return "nada pendiente de deshacer"
    ultima = renglones[-1].split("\t")[0]   # la fecha de la última corrida (como en deshacer)
    cuantos = len([r for r in renglones if r.split("\t")[0] == ultima])
    fecha = datetime.strptime(ultima, "%Y-%m-%d %H:%M:%S")
    return f"{fecha_bonita(fecha)} ({cuantos} archivo(s))"


def actualizar_estado():
    """Escribe la línea de arriba. Se llama al abrir la ventana y después de acomodar o deshacer."""
    estado.config(text=f"🕒 Última corrida automática: {ultima_corrida_automatica()}   ·   "
                       f"Último movimiento: {ultimo_movimiento()}")
# =========================================================


# ===================== ABRIR ARCHIVOS DESDE LA TABLA (tu idea) =====================
def ruta_seleccionada():
    """Devuelve la ruta del archivo del renglón seleccionado, o None si no hay ninguno que sirva."""
    seleccion = tabla.selection()   # los renglones seleccionados (normalmente uno)
    if len(seleccion) == 0:
        return None
    ruta = rutas.get(seleccion[0])  # .get() devuelve None si no está (por ejemplo, el renglón gris)
    if ruta is None:
        return None
    if not ruta.exists():
        # Puede pasar si lo moviste mientras tanto (o si ya lo acomodó otro botón).
        resumen.config(text=f"🤔 {ruta.name} ya no está ahí. Dale otra vez a 👀 Ver qué haría.")
        return None
    return ruta


def abrir_carpeta():
    """Abre el explorador de Windows en la carpeta del archivo, con el archivo ya seleccionado."""
    ruta = ruta_seleccionada()
    if ruta is None:
        return
    # explorer /select,"ruta" = "abre la carpeta y marca este archivo".
    # Popen lo abre y NO espera a que cierres el explorador (run sí esperaría).
    subprocess.Popen(f'explorer /select,"{ruta}"')
    resumen.config(text=f"📂 Abrí la carpeta de {ruta.name}")


def abrir_archivo():
    """Abre el archivo con su programa (Word, el lector de PDF, Fotos...). Los programas NO se abren."""
    ruta = ruta_seleccionada()
    if ruta is None:
        return
    if ruta.suffix.lower() in NO_ABRIR:
        abrir_carpeta()
        resumen.config(text=f"🛡️ {ruta.name} es un programa: por seguridad no lo abro, te enseño dónde está.")
        return
    try:
        os.startfile(ruta)   # lo mismo que darle doble clic en el explorador
        resumen.config(text=f"📄 Abrí {ruta.name}")
    except OSError as error:
        # Por ejemplo, si no tienes ningún programa que sepa abrir ese tipo de archivo.
        resumen.config(text=f"⚠️ No pude abrir {ruta.name} ({error})")


# Estas dos funciones reciben un "evento": un paquetito con datos de lo que pasó
# (dónde estaba el mouse, qué tecla...). tkinter lo manda solo cuando usamos bind().
def al_doble_clic(evento):
    # identify_region dice qué parte de la tabla tocaste: "cell" = un renglón, "heading" = un título.
    if tabla.identify_region(evento.x, evento.y) == "cell":
        abrir_archivo()


def al_clic_derecho(evento):
    renglon = tabla.identify_row(evento.y)   # ¿qué renglón está debajo del mouse?
    if renglon in rutas:
        tabla.selection_set(renglon)          # lo seleccionamos, para que se vea cuál es
        menu.tk_popup(evento.x_root, evento.y_root)   # y sacamos el menú justo donde está el mouse
# =========================================================


# ===================== LA VENTANA =====================
ventana = tk.Tk()
ventana.title("Organizador de Descargas")
ventana.geometry("760x500")   # tamaño al abrir: ancho x alto
ventana.minsize(600, 380)     # lo más chiquita que la puedes hacer con el mouse

# Cuando algo truena dentro de un botón, tkinter llama a "report_callback_exception".
# Normalmente solo escribe el error en la terminal (y con doble clic ni la verías).
# Aquí le decimos: "mejor usa MI función", que enseña un cuadrito de error.
ventana.report_callback_exception = mostrar_error

# Un "estilo" cambia cómo se ven TODOS los elementos de un tipo. Aquí: todos los botones (TButton).
estilo = ttk.Style()
estilo.configure("TButton", font=("Segoe UI", 10), padding=6)

# La ventana se arma en 4 "cajas" (Frame), una debajo de otra, como pisos de un edificio:
#
#   ┌──────────────────────────────┐
#   │ 1. arriba: título y estado   │
#   │ 2. botones                   │
#   │ 3. la tabla                  │  <- este piso crece si agrandas la ventana
#   │ 4. el resumen                │
#   └──────────────────────────────┘

# --- 1. Arriba: el título y la línea de estado ---
arriba = ttk.Frame(ventana, padding=(14, 12, 14, 6))   # padding = espacio por dentro (izq, arriba, der, abajo)
arriba.pack(fill="x")   # fill="x" = que ocupe todo lo ANCHO

titulo = ttk.Label(arriba, text="🗂️ Organizador de Descargas", font=("Segoe UI", 16, "bold"))
titulo.pack(anchor="w")   # anchor="w" = pegado a la izquierda ("w" de west, oeste)

# wraplength = si el texto mide más de 570 pixeles, que se pase al siguiente renglón (en vez de cortarse).
estado = ttk.Label(arriba, text="", foreground="gray", wraplength=570)   # el texto lo pone actualizar_estado()
estado.pack(anchor="w")

if USAR_PRUEBA:
    # Para que nunca se te olvide si estás practicando o usando tus archivos de verdad.
    aviso_prueba = ttk.Label(arriba, text="🧪 MODO PRÁCTICA: usando las carpetas falsas de prueba/",
                             foreground="#c25e00")
    aviso_prueba.pack(anchor="w")
else:
    aviso_real = ttk.Label(arriba, text="📁 Usando tus carpetas de verdad: Descargas y Por acomodar",
                           foreground="#2e7d32")   # verde
    aviso_real.pack(anchor="w")

# --- 2. Los botones, acomodados en una cuadrícula (grid) de filas y columnas ---
#
#        columna 0            columna 1           columna 2
# fila 0 [Ver qué haría]      [Acomodar ahora]    [Deshacer la última vez]
# fila 1 [Ver bitácora]       [Abrir mi escuela]
botones = ttk.Frame(ventana, padding=(14, 6))
botones.pack(fill="x")

boton_ver = ttk.Button(botones, text="👀 Ver qué haría", command=ver_que_haria)
boton_acomodar = ttk.Button(botones, text="✅ Acomodar ahora", command=acomodar_ahora)
boton_deshacer = ttk.Button(botones, text="↩️ Deshacer la última vez", command=deshacer_ultima)
boton_bitacora = ttk.Button(botones, text="📄 Ver bitácora", command=ver_bitacora)
boton_escuela = ttk.Button(botones, text="🏫 Abrir mi escuela", command=abrir_escuela)

# sticky="ew" = que el botón se estire a lo ancho de su casilla ("e" este + "w" oeste).
# padx / pady = espacio por fuera, para que los botones no queden pegados.
boton_ver.grid(row=0, column=0, sticky="ew", padx=4, pady=4)
boton_acomodar.grid(row=0, column=1, sticky="ew", padx=4, pady=4)
boton_deshacer.grid(row=0, column=2, sticky="ew", padx=4, pady=4)
boton_bitacora.grid(row=1, column=0, sticky="ew", padx=4, pady=4)
boton_escuela.grid(row=1, column=1, sticky="ew", padx=4, pady=4)

# weight=1 en las 3 columnas = "repártanse el espacio por igual" (si no, quedarían apretadas a la izquierda).
for columna in [0, 1, 2]:
    botones.columnconfigure(columna, weight=1)

# --- 4. Abajo: el resumen ---
# Truco: este piso se pone ANTES que la tabla, pero pegado al fondo (side="bottom").
# Si lo pusiéramos al final y hicieras la ventana chiquita, la tabla se quedaría con todo
# el espacio y el resumen desaparecería por abajo. pack reparte el lugar en el orden en que lo llamas.
abajo = ttk.Frame(ventana, padding=(14, 6, 14, 12))
abajo.pack(side="bottom", fill="x")

resumen = ttk.Label(abajo, text="Dale clic a un botón para empezar.")
resumen.pack(anchor="w")

consejo = ttk.Label(abajo, text="Tip: doble clic en un archivo para abrirlo · clic derecho para ver su carpeta",
                    foreground="gray")
consejo.pack(anchor="w")

# --- 3. La tabla (Treeview) con su barra para bajar (Scrollbar) ---
medio = ttk.Frame(ventana, padding=(14, 6))
medio.pack(fill="both", expand=True)   # expand=True = este piso se queda con el espacio que sobre

# columns = los nombres INTERNOS de las columnas; show="headings" = sin la columna de "árbol" de la izquierda.
# height=5 = que pida lugar para al menos 5 renglones (si hay más espacio, crece; si hay más archivos, se baja con la barra).
tabla = ttk.Treeview(medio, columns=("archivo", "donde"), show="headings", height=5)
tabla.heading("archivo", text="Archivo")      # el título que se VE
tabla.heading("donde", text="A dónde va")
tabla.column("archivo", width=360)
tabla.column("donde", width=280)

# La barra y la tabla se "conectan" en los dos sentidos:
#   - si mueves la barra, la tabla se recorre   (command=tabla.yview)
#   - si la tabla se recorre (con la ruedita), la barra se mueve   (yscrollcommand=barra.set)
barra = ttk.Scrollbar(medio, orient="vertical", command=tabla.yview)
tabla.configure(yscrollcommand=barra.set)

tabla.pack(side="left", fill="both", expand=True)
barra.pack(side="right", fill="y")

# Los "tags" (etiquetas) sirven para darle estilo a ciertos renglones: un color por grupo.
tabla.tag_configure("gris", foreground="gray")
tabla.tag_configure("escuela", foreground="#1f5fbf")    # azul
tabla.tag_configure("personal", foreground="#8a3fbf")   # morado
tabla.tag_configure("tipo", foreground="#333333")       # casi negro
tabla.tag_configure("error", foreground="#c0392b")      # rojo

# --- Abrir archivos desde la tabla ---
# command= solo existe en los botones. Para todo lo demás (doble clic, clic derecho, teclas)
# se usa bind("<evento>", función).  "<Double-1>" = doble clic con el botón 1 (el izquierdo),
# "<Button-3>" = clic con el botón 3 (el derecho), "<Return>" = la tecla Enter.
tabla.bind("<Double-1>", al_doble_clic)
tabla.bind("<Button-3>", al_clic_derecho)
tabla.bind("<Return>", lambda evento: abrir_archivo())
# lambda = una función chiquita "de una sola línea", sin nombre. Esta recibe el evento y llama a abrir_archivo().

# El menú del clic derecho. tearoff=0 quita una rayita rara que tkinter le pone arriba.
menu = tk.Menu(ventana, tearoff=0)
menu.add_command(label="📄 Abrir archivo", command=abrir_archivo)
menu.add_command(label="📂 Abrir la carpeta donde está", command=abrir_carpeta)

# Un renglón de ejemplo, en gris, para que se vea que la tabla está ahí.
tabla.insert("", "end", values=("(aquí van a salir los archivos)", ""), tags=("gris",))

actualizar_estado()   # al abrir la ventana, la línea de "Última vez" ya sale llena
# =========================================================


# Igual que en organizador.py: la ventana solo se queda abierta si corres ESTE archivo.
# (Así las pruebas pueden importarla, revisarla y cerrarla.)
if __name__ == "__main__":
    ventana.mainloop()
