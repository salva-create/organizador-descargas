# 🗂️ Organizador automático de Descargas

Un programa en **Python** que acomoda solito la carpeta de **Descargas** (y una carpeta "buzón")
según el **nombre** de cada archivo:

- `tarea mate.pdf` → carpeta de la escuela, **Matematicas**
- `Química 2.pdf` → **Ciencias** (entiende acentos y mayúsculas)
- `actividad en clase.docx` → escuela, **Sin materia** (es de la escuela, pero no dice de qué materia)
- `boleto concierto.pdf` → carpeta **personal**
- `nota de voz.ogg` → se queda en Descargas, en **Audio**

Hecho por un estudiante que estaba aprendiendo Python desde cero, paso a paso. 🐍

---

## ✨ Qué hace

Revisa los archivos y sigue estas reglas **en orden** (la primera que se cumple, gana):

| # | Si el nombre del archivo… | Va a |
|---|---|---|
| 1 | dice una **materia** (`mate`, `quimica`, `ingles`, `compu`…) | La carpeta de esa materia (si dice dos materias: `Sin materia`) |
| 2 | dice `salva`, `personal` o `mio` | La carpeta **personal** |
| 3 | es un documento con palabras de escuela (`actividad`, `tarea`, `examen`, `parcial`…) | Escuela → `Sin materia` |
| 4 | es un documento sin nada de lo anterior | La carpeta **personal** |
| 5 | es foto, audio, video, etc. | Descargas, en la carpeta de su tipo (`Imagenes`, `Audio`, `Videos`…) |

Busca **palabras completas**: `materiales.pdf` **no** se va a Matemáticas, aunque tenga "mate" adentro.

### 🛡️ Seguridad
- **Simulacro por defecto**: si no escribes `--de-verdad`, solo te dice qué haría, sin mover nada.
- **Nunca borra ni sobrescribe**: si ya existe `tarea.pdf`, el nuevo se llama `tarea (2).pdf`.
- **Registro y deshacer**: anota cada movimiento en `registro.txt` y puede regresar todo a como estaba.
- No toca carpetas, descargas a medias (`.crdownload`, `.part`), archivos de Windows (`desktop.ini`)
  ni temporales de Office (`~$...`).
- Si un archivo está abierto y no se puede mover, avisa y sigue con los demás.
- Si no encuentra alguna carpeta, se detiene sin mover nada.

---

## 🚀 Cómo usarlo

Necesitas **Windows** y **Python 3** (no hace falta instalar nada más).

### 1. Configúralo
Abre `organizador.py` y, en la sección **CONFIGURACIÓN**, cambia:
- las **4 rutas** (`DESCARGAS_REAL`, `ESCUELA_REAL`, `PERSONAL_REAL`, `BUZON_REAL`) a tus carpetas;
- el diccionario **`MATERIAS`**: el nombre de cada carpeta de tu escuela y sus palabras clave.

### 2. Córrelo (desde la carpeta del programa)

```
python organizador.py                         # simulacro: solo dice qué haría
python organizador.py --de-verdad             # organiza de verdad
python organizador.py --deshacer              # dice qué regresaría
python organizador.py --deshacer --de-verdad  # deshace la última vez, de verdad
python organizador.py --automatico            # para el Programador de tareas (ver abajo)
python organizador.py --ayuda                 # muestra la ayuda
```

**Siempre corre primero el simulacro** y revisa la lista antes de usar `--de-verdad`.

**El botón:** `Acomodar ahora.bat` hace lo mismo que `--de-verdad` con un **doble clic**, sin abrir
la terminal. Abre una ventana, acomoda todo en ese momento (aunque lo hayas usado hace poco)
y te enseña el resumen. Para tenerlo a la mano, haz clic derecho sobre él →
"Mostrar más opciones" → "Enviar a" → "Escritorio (crear acceso directo)".

### 🪟 O usa la ventana

`ventana.pyw` es una mini app con botones (hecha con `tkinter`, que ya viene con Python):

```
┌─ Organizador de Descargas ─────────────────────────────────────┐
│ 🕒 Última corrida automática: hoy 7:00 am (2 archivo(s))        │
│ [👀 Ver qué haría] [✅ Acomodar ahora] [↩️ Deshacer la última vez]│
│ [📄 Ver bitácora]  [🏫 Abrir mi escuela]                         │
│  Archivo                    │ A dónde va                        │
│  tarea historia.docx        │ escuela/Historia                  │
│  foto.jpg                   │ descargas/Imagenes                │
│ ✅ Acomodé 2 archivo(s) → 1 a la escuela, 0 a personal, 1 por tipo│
└────────────────────────────────────────────────────────────────┘
```

| Botón | Qué hace |
|---|---|
| 👀 **Ver qué haría** | El simulacro, en la tabla (azul = escuela, morado = personal, negro = por tipo) |
| ✅ **Acomodar ahora** | Mueve de verdad y enseña lo que movió (en rojo lo que no se pudo) |
| ↩️ **Deshacer la última vez** | Pregunta "¿Seguro?" y regresa todo a su lugar |
| 📄 **Ver bitácora** | Abre `bitacora.txt` (lo que hicieron las corridas automáticas) |
| 🏫 **Abrir mi escuela** | Abre la carpeta de la escuela |

En la tabla: **doble clic** abre el archivo, y **clic derecho** abre la carpeta donde está.
Por seguridad, los programas (`.exe`, `.msi`, `.bat`…) no se abren: solo se enseña su carpeta.
Arriba dice cuándo fue la última corrida automática y el último movimiento.

Para abrirla:
```
python ventana.pyw            # con tus carpetas de verdad
python ventana.pyw --prueba   # con las carpetas falsas de práctica
```
Para abrirla con doble clic y **sin la terminal negra**, crea un acceso directo en el Escritorio
(clic derecho → Nuevo → Acceso directo) con esto, cambiando las rutas por las tuyas:
```
"C:\ruta\a\pythonw.exe" "C:\ruta\al\proyecto\ventana.pyw"
```
(Para saber dónde está tu `pythonw.exe`, escribe en PowerShell: `(Get-Command pythonw).Source`)

### 3. (Opcional) Que corra solo todos los días
El modo `--automatico` mueve de verdad, **no toca lo que usaste en la última hora** (por si sigues
trabajando en ello) y escribe todo en `bitacora.txt`, porque cuando corre solo no hay pantalla.
Si acomodó algo, te **avisa con una notificación de Windows** (se apaga con `MOSTRAR_AVISOS = False`).

Para que corra a las 7:00 am y a las 11:00 pm, abre **PowerShell** en la carpeta del programa y pega esto:

```powershell
$pw = (Get-Command pythonw).Source
$aqui = (Get-Location).Path
$accion = New-ScheduledTaskAction -Execute $pw -Argument "`"$aqui\organizador.py`" --automatico" -WorkingDirectory $aqui
$ajustes = New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
Register-ScheduledTask -TaskName "Organizador de Descargas - 7am" -Action $accion -Trigger (New-ScheduledTaskTrigger -Daily -At "7:00") -Settings $ajustes
Register-ScheduledTask -TaskName "Organizador de Descargas - 11pm" -Action $accion -Trigger (New-ScheduledTaskTrigger -Daily -At "23:00") -Settings $ajustes
```

Para pausarlas o borrarlas: abre **Programador de tareas** desde el menú Inicio y búscalas por nombre.

**Tip:** ancla tu carpeta buzón a **Acceso rápido** (clic derecho → "Anclar a Acceso rápido"),
y te aparecerá cada vez que le des "Guardar como".

---

## 🧪 Pruebas

Antes de tocar archivos reales, todo se prueba con **archivos falsos** (vacíos):

```
python crear_prueba.py                         # crea las carpetas falsas en prueba/
python organizador.py --prueba --de-verdad     # organiza las carpetas falsas
```

Luego compara el resultado con [`prueba/ESPERADO.md`](prueba/ESPERADO.md), la hoja de respuestas
que dice a dónde debe ir cada archivo de prueba y qué regla está probando.
Con `--prueba`, el programa usa su propio registro y nunca toca tus carpetas reales.

---

## 📁 Archivos

| Archivo | Qué es |
|---|---|
| `organizador.py` | El programa (las reglas; también se puede usar desde otro programa con `import organizador`) |
| `ventana.pyw` | La ventana con botones |
| `Acomodar ahora.bat` | El botón: acomoda todo con doble clic |
| `crear_prueba.py` | Crea (o reinicia) las carpetas falsas de práctica |
| `prueba/ESPERADO.md` | La hoja de respuestas de las pruebas |
| `.gitignore` | Lista de archivos que **no** se suben (registro, bitácora, carpetas de prueba) |

## 🐍 Lo que aprendí haciéndolo
Variables, listas, diccionarios, `if`/`elif`, `for`, `while`, `break`/`continue`, funciones (`def` y `return`),
`pathlib`, `shutil`, leer y escribir archivos (`open` y `with`), quitar acentos con `unicodedata`,
`try`/`except`, argumentos de la terminal (`sys.argv`), fechas con `datetime`,
correr otros programas con `subprocess` (para las notificaciones) y el Programador de tareas de Windows.

Y con la ventana: `import` de mi propio archivo con `if __name__ == "__main__":`, funciones con valores
por defecto, listas de diccionarios, interfaces con `tkinter` (`Frame`, `pack`, `grid`, `Treeview`,
`Menu`, `messagebox`), eventos con `command=` y `bind`, `lambda`, listas por comprensión,
`try`/`finally`, `strptime` y `timedelta`, y la diferencia entre `python` y `pythonw`.
