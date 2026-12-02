# Dojo

Plataforma local de aprendizaje: **lees** (un libro o una ruta que arma la IA) y **practicas** con
retos verificados.

La práctica funciona sin configurar un proveedor de IA. El servidor escucha en `127.0.0.1`
y rechaza peticiones de otros orígenes.

## Descargar

Cuando haya una versión publicada, abre [GitHub Releases](https://github.com/UnsyncLabs/dojo-learn/releases)
y descarga el archivo para tu equipo en **Assets**.

| Sistema | Archivo | Cómo abrirlo |
| --- | --- | --- |
| Windows (64 bits) | `-setup.exe` o `.msi` | Abre uno de los instaladores y luego busca **Dojo** en el menú Inicio. |
| macOS | `.dmg` | Elige Apple Silicon (M1 o posterior) o Intel según **Acerca de esta Mac**. Abre el archivo, arrastra **Dojo** a **Aplicaciones** y ábrelo desde allí. |
| Linux (x86_64) | `.AppImage` | En las propiedades del archivo, permite ejecutarlo como programa y luego haz doble clic. |

Las primeras versiones se distribuyen sin firma de desarrollador. Si descargaste Dojo de la
publicación oficial y tu equipo ofrece una excepción para ese archivo:

- **Windows.** Si sale «Windows protegió su PC», pulsa **Más información** y después
  **Ejecutar de todas formas**.
- **macOS.** Tras intentar abrir Dojo, entra en **Ajustes del Sistema → Privacidad y
  seguridad**. Pulsa **Abrir igualmente** junto al aviso de Dojo y confirma **Abrir**.
  [Guía de Apple con captura](https://support.apple.com/es-es/102445).

La app incluye Python y las rutas de ejemplo. Linux necesita Bubblewrap para ejecutar Rust
o generar retos. La importación de PDF en Linux necesita también `qpdf` y `pdftotext`.

## Cómo se usa

1. **Ruta** (arriba a la izquierda): una por libro o tema. **＋ Nueva ruta**:
   - **Desde un libro (PDF)**: se leen los marcadores y los títulos de sección de cada capítulo
     (con `qpdf` y `pdftotext`, aislados con bubblewrap) y la IA arma una unidad por capítulo con
     resumen, temas y los proyectos de práctica del libro. Unos 40 s para un libro de 600 páginas.
   - **Con IA**: escribes qué quieres aprender, tu nivel y tu objetivo; la IA propone 6 a 20
     unidades.
   - **Lenguaje de los retos**: Python o Rust. Sin lenguaje, la ruta tiene mapa y progreso pero no
     retos con Run (sirve para temas que no son de programación).
2. **🗺 Mapa**: todas las unidades en orden, agrupadas por parte. Cada una con su estado
   (pendiente, en curso, hecha), temas, retos aprobados y botones:
   - **📖 Leer y practicar**: abre el **Lector** (ver abajo) en ese capítulo.
   - **▶ Practicar**: abre el primer reto de la unidad que no has aprobado.
   - **✨ Generar reto**: La IA crea uno nuevo de esa unidad.
   Arriba: progreso, por dónde vas y tus **puntos débiles** (errores y temas donde más fallas).
3. **Lector** (rutas desde un libro): todo junto en una pantalla.
   - Izquierda: el libro, abierto en el capítulo. Arriba eliges la **sección** (sale del PDF con su
     página) o pasas con ◀ ▶.
   - Derecha: una **mesa de práctica** (editor libre por unidad, con un campo para lo que recibe
     `input()`) para probar los ejemplos y hacer los ejercicios del libro. Debajo, un **chat con
     IA** por unidad: ve tu código, tu salida y la sección que lees, y puedes seguir
     preguntando sobre lo que te respondió (pistas, nunca la solución de un ejercicio del libro).
   - **✨ Reto de esta sección**: si no entendiste la sección o su ejercicio, la IA arma un reto
     nuevo sobre exactamente eso, con otros datos, validado igual que los demás. Desde el reto,
     **← Volver al libro** te deja donde estabas.
   - Debajo, los retos de la unidad.
4. **Práctica**: enunciado a la izquierda, editor a la derecha, y abajo tu salida comparada línea
   por línea con la esperada.

## Cómo funciona

```
Navegador ──► FastAPI (127.0.0.1:8810) ──► ejemplos/ + DOJO_DATOS
   │                    ├──► proveedor de IA opcional (rutas, Ask AI, Revisar y Generar)
   │                    ├──► bubblewrap: soluciones generadas, qpdf y pdftotext
   │                    └──► proceso runner de Rust ──► bubblewrap
   └── iframe (localhost:8810) ──► workers de Python y Jedi
```

- **Run** (o Ctrl+Enter): Python corre en Pyodide en otro origen (`localhost`). Cada caso
  tiene 5 segundos. Rust compila una vez por Run con la edición 2021 y ejecuta cada caso por
  separado con bubblewrap. Los retos Rust usan un archivo, biblioteca estándar y entrada estándar.
- **Autocompletado** (Jedi): al escribir un punto (`spam.`) o dos letras (`pr`) sale la lista de
  nombres posibles con su firma, como en VS Code; Ctrl+Espacio la abre a mano, Enter o Tab elige,
  Esc cierra. Jedi corre con Pyodide en otro Web Worker, sin red. El botón 💡 Autocompletar de la
  barra lo apaga (entonces sólo funciona Ctrl+Espacio); se recuerda en el navegador.
- **Casos**: los chips «Caso 1 ✓ / Caso 2 ✗» cambian el caso que ves; se abre el primero que falla.
- **Progreso**: cada Run se guarda en `datos/dojo.sqlite` (SQLite). Aprobar un reto de una unidad
  pendiente la pasa a «en curso». Marcar una unidad como hecha es cosa tuya.
- **Ask AI**: abre un chat con la IA, uno por reto. La primera vez pide una pista; luego
  escribes y le contestas para seguir el hilo (Enter manda, Shift+Enter salto de línea).
  **💡 Pedir pista** sube de nivel: 1 pista conceptual, 2 señala la línea, 3 ejemplo análogo.
  Nunca la solución. En cada mensaje la IA ve tu código, el caso que miras y su salida de ese
  momento. La conversación se guarda en el navegador (sigue al recargar); **🗑 Nueva** la borra.
  La conversación (hasta 20 mensajes y 12 000 caracteres) viaja en cada petición.
- **Revisar**: cuando pasas todos los casos. Nombres, casos borde, forma más idiomática.
  La revisión entra en el mismo chat, así puedes preguntarle sobre ella.
- **Generar reto**: sólo con conceptos de la unidad y las anteriores, y practicando tus
  puntos débiles si encajan. La IA da solución, casos y 2 o 3 «trampas» (soluciones mal hechas a
  propósito). El servidor ejecuta todo aislado y sólo guarda el reto si la solución da cada salida
  exacta y cada trampa falla algún caso. Si no, reintenta una vez diciéndole a la IA qué falló.

## Para desarrolladores

### Modo navegador (Windows, macOS y Linux)

Necesitas Python 3.11 o posterior. Desde la carpeta del proyecto, prepara primero las librerías
del navegador con `bash herramientas/descargar_vendor.sh`. En Windows, descarga el código como
ZIP, abre Git Bash en la carpeta extraída y ejecuta
`DOJO_VENDOR_PYTHON=python bash herramientas/descargar_vendor.sh`.

1. Crea un entorno con `python -m venv .venv`.
2. Actívalo con `source .venv/bin/activate` en Linux o macOS, o con
   `source .venv/Scripts/activate` en Git Bash para Windows.
3. Ejecuta `python -m pip install .` y después `dojo`. Se abre el navegador automáticamente.
   Puedes usar `dojo --no-browser` y abrir la dirección que aparece en la terminal.

Dojo usa el puerto 8810 si está libre. El registro `dojo.log` y el progreso se guardan en
`~/.local/share/dojo-learn` en Linux, `%LOCALAPPDATA%\dojo-learn` en Windows y
`~/Library/Application Support/dojo-learn` en macOS. Si defines `DOJO_DATOS`, Dojo usa esa
carpeta. El arranque desde el repositorio con `./dojo.sh` sigue usando `datos/`.

La ruta de Python funciona en el navegador. Para ejecutar Rust o generar retos con IA, Dojo
requiere Bubblewrap en Linux. La importación de PDF requiere además `qpdf` y `pdftotext`.
Las rutas de ejemplo, las lecciones y el progreso siguen disponibles sin esas herramientas.

### Compilar la app de escritorio

Instala Python 3.11 o posterior, Rust estable y las
[dependencias de Tauri 2 para tu sistema](https://v2.tauri.app/start/prerequisites/).
Usa Python y Rust nativos de la misma arquitectura. Prepara `web/vendor/` y activa el
entorno virtual como en el apartado anterior. Desde la raíz del proyecto, ejecuta

```bash
python -m pip install . "PyInstaller==6.22.3"
cargo install tauri-cli --version "^2" --locked
python escritorio/construir_sidecar.py
cargo check --manifest-path escritorio/src-tauri/Cargo.toml
cd escritorio
cargo tauri build --bundles appimage
```

En Windows usa `--bundles msi,nsis` y en macOS usa `--bundles dmg`. Busca los
instaladores en `escritorio/src-tauri/target/release/bundle/`. Vuelve a construir el
sidecar si cambias el servidor, la web o los ejemplos. El script escribe el ejecutable en
`escritorio/src-tauri/binaries/` con el target triple nativo. Usa PyInstaller en modo
`--onefile` para que Tauri pueda instalar un solo ejecutable con sus dependencias y recursos.

El workflow de release usa tags `v*` que coincidan con la versión de `tauri.conf.json`.
Los instaladores se suben a un borrador de GitHub Release. Las actualizaciones son manuales.

### Dependencias opcionales y entorno local en Arch Linux

```bash
# Desde el directorio del proyecto
sudo pacman -S bubblewrap util-linux          # aislamiento y límites
sudo pacman -S rust gcc libseccomp            # Run de Rust y filtro adicional
python3 -m venv .venv                         # entorno aislado de Python
.venv/bin/pip install -r requirements.txt     # fastapi, uvicorn, pyyaml, pytest, httpx
herramientas/descargar_vendor.sh              # baja Pyodide y CodeMirror a web/vendor/
.venv/bin/python herramientas/doctor.py        # comprueba dependencias y perfiles de sandbox
# qpdf y pdftotext (poppler) para leer libros: ya están en Omarchy
```

`descargar_vendor.sh` baja los paquetes del registro de npm, comprueba su SHA-512 y copia sólo los
archivos necesarios. Las ruedas de Jedi y parso (autocompletado) no vienen en el paquete npm: se
bajan de la CDN de Pyodide y se comprueban con el sha256 de `pyodide-lock.json`. Después la página
no depende de ningún CDN.

### Arrancar desde el repositorio

```bash
./dojo.sh            # abre http://127.0.0.1:8810
```

Para parar: Ctrl+C. Cualquier argumento extra pasa a uvicorn (por ejemplo `./dojo.sh --reload`
para que el servidor se reinicie solo cuando editas el código).

La primera carga de Python tarda unos segundos ("Cargando Python…" arriba a la derecha).

## Datos y ejemplos

`DOJO_DATOS` es la raíz local de tus datos. En el repositorio, por defecto es `datos/` y queda fuera de Git.
Contiene `rutas/`, `retos/`, `libros/`, `secciones/`, `perfil.yaml` y `dojo.sqlite`.

Las rutas de demostración y sus retos vienen en `ejemplos/`, de sólo lectura. Se cargan junto
con tu contenido. Si un ID coincide, se usa tu YAML y queda un aviso en el log. Los
generadores escriben en tus carpetas de datos.

Para ajustar la práctica, copia `perfil.ejemplo.yaml` a `DOJO_DATOS/perfil.yaml` y edita
`intereses` y `nivel`. Sin intereses se usan temas cotidianos variados. `idioma: es`
registra la preferencia del perfil.

El progreso se guarda por ID de unidad. Al abrir una base anterior, Dojo crea una copia
`dojo.sqlite.bak-<fecha>` y migra el progreso. Para unidades antiguas sin `id`, deriva
`u01`, `u02`, etc. de su número. Si vas a renumerarlas, fija primero esos IDs en el YAML.
Un reto puede indicar `unidad_id` para seguir asociado a su unidad tras renumerarla.

## Añadir un reto a mano

Crea `DOJO_DATOS/retos/<id>.yaml` (el nombre del archivo tiene que ser igual al `id`):

```yaml
id: u01-mi-reto
titulo: Mi reto
ruta: python-start           # id de la ruta
unidad: 1                    # número de unidad de esa ruta
unidad_id: primer-programa   # id estable opcional de esa unidad
tema: salida
dificultad: facil            # facil | medio | dificil
enunciado: |
  Markdown: párrafos, listas `1.` y `-`, `código`, **negrita**, bloques ```.
codigo_inicial: ""           # opcional
casos:                       # uno o más
  - entrada: []              # lo que devolverá cada input(), en orden ([] si no hay input)
    salida_esperada: |
      10
pistas:                      # de menos a más detalle
  - ...
solucion: |                  # nunca se manda al navegador; sólo la ven el tutor y el revisor
  ...
trampas:                     # opcional: soluciones mal hechas que deben fallar algún caso
  - |
    ...
```

(El formato viejo, con `entrada` y `salida_esperada` sueltos, sigue valiendo como un solo caso.)

Luego valida y reinicia el servidor (los retos se leen al arrancar):

```bash
.venv/bin/python herramientas/validar.py               # ejemplos de la demo
.venv/bin/python herramientas/validar.py u01-mi-reto   # un reto del catálogo
```

`validar.py` usa bubblewrap para ejecutar las soluciones y trampas de ambas demos. Comprueba
cada `salida_esperada` y exige una diferencia detectable para cada trampa. Sale con código 0 si todo pasa y 1 si algo falla.

## Conectar la IA

### IA gratis

- **Gratis con tu cuenta de Google.** En **Conectar IA**, abre [Google AI Studio](https://aistudio.google.com/apikey),
  crea una clave API, pégala en la primera tarjeta y pulsa **Guardar y probar**. Gemini 4 Hydrogen
  tiene un cupo gratis por proyecto. Google puede usar lo que envías, incluido tu código, para
  mejorar sus productos. Google exige 18 años o más y limita la disponibilidad por región.
  [Términos de Gemini API](https://ai.google.dev/gemini-api/terms).
- **Gemini con Antigravity.** Usa una cuenta personal de Google, abre la tarjeta **Gemini**,
  instala Antigravity, inicia sesión y pulsa **Probar**. El plan gratis tiene un límite semanal
  y está disponible a partir de los 18 años. [FAQ de Antigravity](https://antigravity.google/docs/faq/).

### Otros proveedores y claves

Abre **Conectar IA** en la bienvenida o entra en **Ajustes de IA**. Cada tarjeta muestra si
el proveedor está instalado, tiene una sesión abierta y respondió a la prueba.

1. Elige **Claude**, **ChatGPT** (Codex) o **Gemini** (Antigravity). Si falta el programa,
   pulsa **Instalar** y comprueba el origen de la descarga en el diálogo. Si ves **Abrir
   descarga oficial**, sigue la guía y vuelve a Dojo para pulsar **Volver a detectar**.
2. Pulsa **Iniciar sesión** y termina en el navegador. Antigravity abre la guía de Google.
   El estado de su sesión queda desconocido hasta que responda a la prueba.
3. Pulsa **Probar** para enviar un mensaje breve y activar el proveedor.

Si ya tienes una clave, abre **Tengo una clave API**, elige el proveedor, introduce la clave
y pulsa **Probar**. Puedes elegir **Sin IA** cuando quieras.

| Proveedor | Configuración |
| --- | --- |
| `anthropic_api` | `ANTHROPIC_API_KEY`. Usa Haiku 5.5 para las pistas y Sonnet 5.5 para las tareas que requieren más capacidad. |
| `openai_api` | `OPENAI_API_KEY`. Define `ia.modelos.rapido` e `ia.modelos.listo` en `perfil.yaml` con modelos compatibles con salidas estructuradas. |
| `gemini_api` | `GEMINI_API_KEY`. Usa Gemini 4 Hydrogen en ambos niveles. |
| `codex_cli` | Inicia sesión con ChatGPT. Dojo solicita el modo de solo lectura y exige que el diagnóstico local confirme que las herramientas están desactivadas. |
| `antigravity_cli` | Inicia sesión con Google siguiendo la guía oficial. El perfil de Antigravity debe estar libre de hooks y plugins personales. |
| `claude_cli` | Instala `claude` e inicia sesión en la CLI. Consume la cuota de tu plan. Para aplicaciones, Anthropic recomienda la API con una clave propia. [Términos y autenticación de Claude Code](https://code.claude.com/docs/en/legal-and-compliance). |

Puedes guardar una clave desde el panel en `DOJO_DATOS/claves.env` (permisos `600`), con una
entrada `VARIABLE=valor` por línea. Las variables de entorno tienen prioridad. Dojo avisa en el
registro e ignora ese archivo si el grupo u otros usuarios tienen acceso. Las CLI autentican con su
propio inicio de sesión. El modelo de cada nivel se puede cambiar en `perfil.yaml`. Revisa
`ia.modelos` al cambiar de proveedor si ya tenías modelos personalizados.

Al pedir una función de IA, Dojo puede enviar al proveedor elegido el código que estás practicando,
las entradas, salidas y errores, el historial reciente del chat, los intereses del perfil y
fragmentos del PDF. Las llamadas de ayuda también pueden incluir la solución de referencia, que el
tutor usa para orientar las pistas. Las CLI se ejecutan en una carpeta temporal vacía. En Linux,
si Bubblewrap está instalado, la CLI conserva la red y sólo ve la configuración de su proveedor
en tu carpeta personal.

## Variables de entorno

| Variable | Por defecto | Para qué |
| --- | --- | --- |
| `DOJO_PUERTO` | `8810` | Puerto (para una instancia de pruebas) |
| `DOJO_DATOS` | `datos/` | Raíz de los datos locales |
| `DOJO_RETOS` | `DOJO_DATOS/retos/` | Carpeta de retos de usuario, configurable para pruebas |
| `DOJO_RUTAS` | `DOJO_DATOS/rutas/` | Carpeta de rutas de usuario, configurable para pruebas |

Instancia de pruebas que no toca tus datos:

```bash
DOJO_PRUEBA=$(mktemp -d)
DOJO_PUERTO=8811 DOJO_DATOS="$DOJO_PRUEBA" ./dojo.sh
```

## Tests

```bash
.venv/bin/pytest            # servidor, retos, ejecutor aislado, Ask AI/Revisar/Generar con un proveedor falso
node --test tests/js/*.test.mjs
```

## Límites conocidos

- La app de escritorio elige un puerto libre al arrancar. El progreso y el perfil se guardan
  en disco. Los borradores y chats del WebView dependen del puerto y pueden no reaparecer
  al volver a abrir Dojo.
- Rutas y retos se leen al arrancar; los que creas desde la página se añaden solos, pero si
  editas un YAML a mano hay que reiniciar el servidor.
- Para leer un libro hacen falta marcadores (bookmarks) en el PDF. Sin ellos, la IA arma la
  ruta sólo con el índice de las primeras páginas y no hay botón «Leer» por capítulo.
- El PDF se guarda en `DOJO_DATOS/libros/`. Las secciones de cada capítulo se leen la
  primera vez que abres el Lector y se guardan en `DOJO_DATOS/secciones/`.
- No se puede saber en qué página del PDF estás si te mueves con el scroll del visor; el selector
  de sección sólo cambia cuando lo usas tú. Antes de pedir un reto, elige la sección.

## Añadir otro lenguaje

1. `servidor/lenguajes.py`: una entrada con nombre, extensión, modo del editor y `disponible`.
2. `web/runners/<lenguaje>.mjs`: una clase `Runner` con la misma forma que `python.mjs`
   (`listo`, `correr(codigo, entrada)`, `detener()`), registrada en `web/runners/index.mjs`.
   Opcional: una clase `Completador` (`completar(codigo, linea, columna)`, `detener()`) para el
   autocompletado; sin ella el editor funciona igual, sin sugerencias.
3. `servidor/ejecutor.py`: el comando para validar soluciones de ese lenguaje.
4. El modo de CodeMirror en `web/vendor/codemirror/`.

- El tutor y el generador siguen un prompt: «nunca la solución» es una instrucción, no una
  garantía. Si una pista o un reto generado se pasa de explícito, edítalo en `DOJO_DATOS/retos/`.
- Rust usa `MemoryMax=1G` y `TasksMax=32` en un scope de usuario de systemd. Si el
  scope no está disponible, el respaldo aplica `RLIMIT_NPROC=32` por UID y
  `RLIMIT_AS` por proceso. `doctor.py` avisa cuando se usa el respaldo.
- Las pruebas de navegador usan Chromium y ChromeDriver y arrancan con datos temporales.
- Pyodide no puede limitar la memoria de forma estricta; un programa que la llene puede colgar la
  pestaña (recárgala).
- Módulos que necesitan el sistema real (archivos de tu disco, `subprocess`, red) no funcionan en
  Pyodide. Para los capítulos de automatización hará falta otro runner.

### Español e inglés

El selector ES / EN guarda el idioma en `perfil.yaml` y conserva la vista, el
progreso y los borradores. En la API, añade `?lang=es` o `?lang=en` para elegir
el idioma de una petición. Si falta una traducción, se usa el otro idioma y
la respuesta indica `traduccion_faltante`.

Una ruta nueva por carpetas declara `version_esquema: 1` en
`rutas/<id>/ruta.yaml`. Las unidades declaran un `id` estable, `orden` y, si
corresponde, una lista de `prerrequisitos` con los IDs de otras unidades.
Cada carpeta `unidades/<NN>-<unidad_id>/` puede incluir `leccion.es.md`,
`leccion.en.md` y `retos/<reto_id>.yaml`. Los retos de una unidad heredan su
ruta e ID. La carpeta de la unidad se reconoce por su ID. Los archivos
referenciados deben quedar dentro de su ruta. Los YAML planos siguen
funcionando con los mismos IDs. Los campos de texto de un solo idioma son
cadenas, y los campos bilingües usan un mapa con `es` y `en`.

En el Lector, los bloques Markdown marcados con `python run` o `rust run`
se pueden copiar a la mesa de práctica con un botón y ejecutar allí.

### Comparación y validación de salidas

La salida esperada de cada caso se comparte entre los dos idiomas. Para
compararla, Dojo convierte CRLF en LF, quita espacios y tabulaciones al
final de cada línea e ignora un salto de línea final. Las líneas vacías
adicionales y la sangría al comienzo de línea cuentan. El prompt pasado a
`input()` se suprime en Python. La salida estándar de Rust incluye cualquier
texto que el programa imprima para pedir entrada.

`.venv/bin/python herramientas/validar.py` valida los ejemplos en modo
estricto. Comprueba las dos traducciones, las lecciones, los
prerrequisitos, las soluciones y las trampas. El modo estricto avisa si
una palabra de la salida esperada de un reto bilingüe no aparece
literalmente en ambos enunciados. Cada trampa debe compilar y producir una
salida distinta en algún caso. Con `trampa_puede_fallar: true` también vale
un error de ejecución. Usa `--usuario` para validar datos propios sin
exigir traducciones y `--solo-estructura` para comprobar el catálogo sin
ejecutar código.
