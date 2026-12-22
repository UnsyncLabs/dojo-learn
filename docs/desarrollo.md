<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Referencia de desarrollo

[Readme en español](../README.es.md) · [Readme in English](../README.md)

## Cómo funciona

```
Navegador ──► FastAPI (127.0.0.1:8810) ──► ejemplos/ + DOJO_DATOS
   │                    ├──► proveedor de IA opcional (rutas, Ask AI, Revisar y Generar)
   │                    ├──► bubblewrap: soluciones generadas
   │                    └──► proceso runner de Rust ──► bubblewrap
   └── iframe (localhost:8810) ──► workers de Python, Jedi y PDF.js
```

- **Run** (o Ctrl+Enter): Python corre en Pyodide en otro origen (`localhost`). Cada caso
  tiene 5 segundos. Rust compila una vez por Run con la edición 2024 y ejecuta cada caso por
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

Necesitas Python 3.11 y Node.js 22 o posteriores para desarrollar. La app instalada ya incluye
la web compilada y se ejecuta sin Node.js. Desde la carpeta del proyecto, prepara las librerías
del navegador con `bash herramientas/descargar_vendor.sh`. En Windows, descarga el código como
ZIP, abre Git Bash en la carpeta extraída y ejecuta
`DOJO_VENDOR_PYTHON=python bash herramientas/descargar_vendor.sh`.

1. Crea un entorno con `python -m venv .venv`.
2. Actívalo con `source .venv/bin/activate` en Linux o macOS, o con
   `source .venv/Scripts/activate` en Git Bash para Windows.
3. Compila la web con `npm ci && npm run build` desde la raíz.
4. Ejecuta `python -m pip install .` y después `dojo`. Se abre el navegador automáticamente.
   Puedes usar `dojo --no-browser` y abrir la dirección que aparece en la terminal.

Dojo usa el puerto 8810 si está libre. El registro `dojo.log` y el progreso se guardan en
`~/.local/share/dojo-learn` en Linux, `%LOCALAPPDATA%\dojo-learn` en Windows y
`~/Library/Application Support/dojo-learn` en macOS. Si defines `DOJO_DATOS`, Dojo usa esa
carpeta. El arranque desde el repositorio con `./dojo.sh` sigue usando `datos/`.

La ruta de Python funciona en el navegador. Para ejecutar Rust o generar retos con IA, Dojo
requiere aislamiento. El lector de PDF se descarga cuando se usa por primera vez.
Las rutas de ejemplo, las lecciones y el progreso siguen disponibles sin esas herramientas.

### Compilar la app de escritorio

Instala Python 3.11 o posterior, Rust estable y las
[dependencias de Tauri 2 para tu sistema](https://v2.tauri.app/start/prerequisites/).
Usa Python y Rust nativos de la misma arquitectura. Prepara `web/vendor/` y activa el
entorno virtual como en el apartado anterior. Desde la raíz del proyecto, ejecuta

```bash
npm ci
npm run build
bash escritorio/instalar_pyinstaller.sh .
cargo install tauri-cli --version "^2" --locked
python escritorio/construir_sidecar.py
cargo check --manifest-path escritorio/src-tauri/Cargo.toml
cd escritorio
cargo tauri build --bundles appimage --config '{"bundle":{"createUpdaterArtifacts":false}}'
```

En Windows usa `--bundles msi,nsis` y en macOS usa `--bundles dmg`. Busca los
instaladores en `escritorio/src-tauri/target/release/bundle/`. Vuelve a construir el
sidecar si cambias el servidor, la web o los ejemplos. El script escribe el ejecutable en
`escritorio/src-tauri/binaries/` con el target triple nativo. En Linux y macOS usa
PyInstaller en modo `--onefile` para que Tauri instale un solo ejecutable con sus
dependencias y recursos. En Windows usa `--onedir`: el servidor va como carpeta en
`binaries/servidor-windows/` y `tauri.windows.conf.json` la instala como recurso en
`servidor/`. Así no se descomprime en la carpeta temporal en cada arranque, algo que los
antivirus suelen marcar. En Windows, `instalar_pyinstaller.sh` además compila el
bootloader de PyInstaller desde el código fuente (necesita Visual Studio con C++), porque
el bootloader precompilado es el mismo de muchos programas maliciosos.

El comando anterior crea un instalador de prueba sin artefactos de actualización.
El workflow de release crea los artefactos firmados según [Contributing](../CONTRIBUTING.md#releases).

### Dependencias opcionales y entorno local en Arch Linux

```bash
# Desde el directorio del proyecto
sudo pacman -S bubblewrap util-linux          # aislamiento y límites
sudo pacman -S rust gcc libseccomp            # Run de Rust y filtro adicional
python3 -m venv .venv                         # entorno aislado de Python
.venv/bin/pip install -r requirements.txt     # fastapi, uvicorn, pyyaml, pytest, httpx
herramientas/descargar_vendor.sh              # baja Pyodide y CodeMirror a web/vendor/
npm ci && npm run build                      # compila web/src/ en web/dist/
.venv/bin/python herramientas/doctor.py        # comprueba dependencias y perfiles de sandbox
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

Las rutas incluidas y sus retos vienen en `ejemplos/`, de sólo lectura. Se cargan junto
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

## Configuración avanzada de IA

La [guía para alumnos](../README.es.md#conectar-la-ia) explica cómo conectar cada proveedor.
También puedes configurar `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` o `GEMINI_API_KEY` como
variable de entorno o en `DOJO_DATOS/claves.env` (una entrada `VARIABLE=valor` por línea).
Las variables de entorno tienen prioridad. En Linux y macOS, el archivo requiere permisos
`600`. En Windows usa los permisos de la carpeta de datos del usuario.

El asistente guarda el modelo de cada API para ambos niveles. Para elegir modelos distintos,
edita `ia.por_proveedor.<proveedor>.modelos.rapido` y `ia.por_proveedor.<proveedor>.modelos.listo`
en `perfil.yaml`. Para OpenAI, elige modelos compatibles con salidas estructuradas.
Antigravity necesita un perfil sin hooks ni plugins personales. Las protecciones de las
integraciones se describen en la [política de seguridad](../SECURITY.md#threat-model).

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
npm run check              # TypeScript estricto
npm test                   # recompila la web y ejecuta todas las pruebas de Node.js
.venv/bin/pytest            # servidor, retos, ejecutor aislado, Ask AI/Revisar/Generar con un proveedor falso
```

## Límites conocidos

- La app de escritorio elige un puerto libre al arrancar. El progreso y el perfil se guardan
  en disco. Los borradores y chats del WebView dependen del puerto y pueden no reaparecer
  al volver a abrir Dojo.
- Rutas y retos se leen al arrancar; los que creas desde la página se añaden solos, pero si
  editas un YAML a mano hay que reiniciar el servidor.
- Para leer un libro hacen falta marcadores (bookmarks) en el PDF. Sin ellos, la IA arma la
  ruta sólo con el índice de las primeras páginas y no hay botón «Leer» por capítulo.
- El PDF y su extracción se guardan en `DOJO_DATOS/libros/`. Al abrir un libro anterior sin
  extracción, el navegador la genera. Las secciones de cada capítulo se guardan en
  `DOJO_DATOS/secciones/`.
- No se puede saber en qué página del PDF estás si te mueves con el scroll del visor; el selector
  de sección sólo cambia cuando lo usas tú. Antes de pedir un reto, elige la sección.

## Añadir otro lenguaje

1. `servidor/lenguajes.py`: una entrada con nombre, extensión, modo del editor y `disponible`.
2. `web/src/runners/<lenguaje>.ts`: una clase `Runner` con la misma forma que `python.ts`
   (`listo`, `correr(codigo, entrada)`, `detener()`), registrada en `web/src/runners/index.ts`.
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
