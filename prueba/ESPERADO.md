# ✅ Hoja de respuestas: ¿a dónde debe ir cada archivo de prueba?

Los archivos de `descargas/` están **vacíos** (pesan 0 bytes): solo nos importa su **nombre**.
Cada uno está pensado para probar una regla del plan.

| Archivo en `descargas/`          | Debe ir a                                   | Qué regla prueba |
|----------------------------------|---------------------------------------------|------------------|
| tarea mate.pdf                   | escuela/Matematicas/**tarea mate (2).pdf**  | Materia + nombre repetido (ya hay uno ahí) |
| Examen_MATE_parcial.docx         | escuela/Matematicas                         | Mayúsculas y `_` como separador |
| Química 2.pdf                    | escuela/Ciencias                            | Acentos (química = quimica) |
| practica-fisica.pptx             | escuela/Ciencias                            | `-` como separador |
| video ingles presentacion.mp4    | escuela/ingles                              | Materia en un video |
| INGLÉS audio.ogg                 | escuela/ingles                              | Materia en un audio + mayúsculas + acento |
| ensayo español.docx              | escuela/Español                             | La ñ |
| resumen historia.pdf             | escuela/Historia                            | Materia normal |
| dibujo arte.png                  | escuela/Arte                                | Materia en una imagen |
| trabajo compu.docx               | escuela/**Computacion** (se crea sola)      | Materia nueva, sin carpeta todavía |
| computadora nueva.jpg            | descargas/Imagenes                          | "compu" como pedacito NO cuenta |
| tarea mate y ciencias.pdf        | escuela/**Sin materia**                     | Coincide con 2 materias |
| materiales.pdf                   | **personal**                                | "mate" como pedacito NO cuenta + documento sin nada de escuela (regla 4) |
| actividad en clase.docx          | escuela/**Sin materia**                     | Documento con palabra de escuela, sin materia (regla 3) |
| boleto concierto.pdf             | **personal**                                | Documento sin nada de escuela (regla 4) |
| audio salva.ogg                  | **personal**                                | Dice "salva": personal aunque sea audio (regla 2) |
| foto personal.jpg                | **personal**                                | Dice "personal" (regla 2) |
| receta tomate.jpg                | descargas/Imagenes                          | "mate" como pedacito NO cuenta |
| artesanias.jpg                   | descargas/Imagenes                          | "arte" como pedacito NO cuenta |
| salva proyecto.pdf               | **personal**                                | Dice "salva": la regla 2 gana a la 3, aunque diga "proyecto" |
| nota de voz.ogg                  | descargas/Audio                             | Sin materia → por tipo |
| foto playa.jpeg                  | descargas/Imagenes                          | Sin materia → por tipo |
| meme.png                         | descargas/Imagenes                          | Sin materia → por tipo |
| video chistoso.mp4               | descargas/Videos                            | Sin materia → por tipo |
| programa.zip                     | descargas/Comprimidos                       | Sin materia → por tipo |
| instalador.exe                   | descargas/Instaladores                      | Sin materia → por tipo |
| archivo raro.bin                 | descargas/Otros                             | Extensión desconocida |
| descargando.pdf.crdownload       | **se queda donde está**                     | Descarga a medias: no se toca |
| desktop.ini                      | **se queda donde está** (ni se menciona)    | Archivo de Windows: no se toca |
| ~$tarea mate.docx                | **se queda donde está**                     | Temporal de Word: no se toca (aunque diga "mate") |
| una carpeta/  (es carpeta)       | **se queda donde está**                     | Las carpetas no se tocan |

### Buzón falso (`buzon/`)

| Archivo en `buzon/`              | Debe ir a                                   | Qué regla prueba |
|----------------------------------|---------------------------------------------|------------------|
| tarea historia revolucion.docx   | escuela/Historia                            | El buzón se revisa igual que Descargas |
| foto del pizarron.jpg            | **descargas**/Imagenes                      | Regla 5 desde el buzón: se va a Descargas |
| recien guardado mate.docx        | normal: escuela/Matematicas · **con `--automatico`: se queda en el buzón** | Archivo usado hace menos de 1 hora |

En `--automatico` todos los demás archivos parecen de hace 2 días, así que sí se mueven.

**Además:**
- En `escuela/Matematicas` ya existía `tarea mate.pdf`: **debe seguir ahí**, sin cambios (nunca sobrescribir).
- En `escuela/salva` y `escuela/SALVA TEC` **no debe entrar nada**.
