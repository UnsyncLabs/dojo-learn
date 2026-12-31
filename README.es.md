<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol), Claude (Opus 5.5)
-->

<p align="center"><img src="docs/marca/banner-es.jpg" alt="Dojo: aprende a programar, un reto a la vez" width="100%"></p>

# Dojo

[Read in English](README.md)

Dojo es una aplicación para aprender programación con lecciones cortas y retos. Ejecuta tu código y mira qué casos de prueba supera. Puedes seguir las rutas incluidas sin una cuenta de IA o conectar un tutor cuando necesites una pista.

![Resolver un reto en Dojo: escribir el código, pulsar Run y ver todos los casos en verde](docs/capturas/en-solve-challenge.gif)

![Bienvenida con las rutas y el entorno local](docs/capturas/es-01-welcome.png)

[Más capturas](docs/capturas/README.md)

## Descargar

Abre [GitHub Releases](https://github.com/UnsyncLabs/dojo-learn/releases), despliega **Assets** y elige el instalador para tu equipo. Puedes empezar a practicar Python en cuanto abras Dojo.

| Sistema | Descarga |
| --- | --- |
| Windows (64 bits) | `-setup.exe` o `.msi` |
| macOS | `.dmg` para Apple Silicon o Intel |
| Linux (x86-64) | `.AppImage` |

Sigue la [guía de instalación](INSTALL.es.md) para abrir la app y manejar los avisos de seguridad. Para ejecutar retos con compiladores nativos y generar retos hacen falta herramientas adicionales en Linux.

## Conectar la IA

Pulsa **Conectar IA** en la bienvenida y elige una opción. Puedes volver a **Sin IA** en cualquier momento.

- **Gemini con una cuenta de Google gratuita.** Abre Google AI Studio desde la primera tarjeta, inicia sesión, crea una clave API, pégala en Dojo, elige un modelo y pulsa **Guardar y probar**. El nivel gratuito tiene límites de uso y de región. Google puede usar lo que envías, incluido tu código, para mejorar sus productos. [Términos de Gemini API](https://ai.google.dev/gemini-api/terms)
- **Gratis y rápido: Groq.** Desde la tarjeta de Groq, crea una clave API, pégala en Dojo, elige GPT-OSS 120B o 20B y pulsa **Guardar y probar**. El nivel gratuito tiene límites de uso. Por defecto, Groq no guarda tus peticiones ni respuestas ni las usa para entrenar. [Claves de Groq](https://console.groq.com/keys) · [Controles de datos de Groq](https://console.groq.com/docs/your-data)
- **Gemini con Antigravity.** Abre **Ajustes**, busca la tarjeta de **Antigravity**, pulsa **Iniciar sesión** y completa el proceso en tu navegador. Luego pulsa **Probar**. El plan gratis tiene un límite semanal. [Preguntas frecuentes de Antigravity](https://antigravity.google/docs/faq/)
- **Claude o ChatGPT.** Elige **Claude** para Claude Code (Claude Pro o Max) o **ChatGPT** para Codex (ChatGPT Plus o Pro). Si hace falta, pulsa **Instalar** o abre la descarga oficial y sigue sus instrucciones. Vuelve a Dojo, pulsa **Iniciar sesión**, termina en el navegador y pulsa **Probar**. Las solicitudes consumen el cupo de tu suscripción. Anthropic recomienda su API para aplicaciones. [Términos de Claude Code](https://code.claude.com/docs/en/legal-and-compliance)
- **Tu propia clave API.** En **Tengo una clave API**, elige Anthropic, OpenAI, Gemini u OpenRouter. Pega tu clave, elige un modelo y prueba la conexión. OpenAI requiere un ID de modelo. OpenRouter usa `openrouter/free` por defecto y ofrece 50 peticiones gratis al día para cuentas sin créditos comprados. Puedes escribir un ID de modelo propio. Los cobros dependen del modelo y la cuenta, y la retención de datos depende del proveedor del modelo. [Claves de OpenRouter](https://openrouter.ai/keys) · [Privacidad de OpenRouter](https://openrouter.ai/docs/features/privacy-and-logging)

Si tu proveedor se satura o alcanza su cupo, Dojo puede reenviar la petición a un modelo del nivel gratuito de Groq, Gemini u OpenRouter usando una clave que hayas guardado. Dojo indica qué proveedor respondió. Puedes desactivar **Usar otro proveedor gratis si el mío está saturado** en el asistente.

Codex y Antigravity requieren aislamiento activo mediante Bubblewrap en Linux o AppContainer en Windows. Dojo comprueba el aislamiento de Windows al arrancar. Ambos proveedores estarán disponibles próximamente en macOS.

Revisa lo que piensas compartir antes de pedir ayuda al tutor. Consulta [Privacidad y seguridad](#privacidad-y-seguridad) para saber qué envía Dojo.

## Rutas incluidas

**Python desde cero** tiene 15 unidades, y **C++ desde cero**, **Java desde cero** y **Rust desde cero** tienen 14 cada una, con lecciones en español e inglés. La unidad 0 te prepara y la 13 enseña a seguir programando en un editor como VS Code. Python desde cero trae además un reto **Depura** en cada unidad de la 0 a la 12, donde arreglas un programa que viene con un fallo, y una unidad final para encontrar y arreglar errores. Elige una ruta, abre **Mapa** y empieza donde dice **Continúa donde lo dejaste**. Puedes cambiar el idioma con **ES / EN** y conservar el progreso.

Después de Python desde cero puedes seguir con **Python intermedio** (13 unidades: archivos, CSV y JSON, módulos, clases), **Estructuras de datos con Python** (12 unidades: de pilas y colas a árboles, grafos y un proyecto de ruta más corta) y **SQL y bases de datos con Python** (12 unidades: de la primera consulta a las transacciones y la base de datos de una tienda).

Al elegir una ruta, Dojo ofrece descargar su lenguaje y muestra el tamaño antes de que aceptes. Python descarga unos 15 MB de jsDelivr, incluido el autocompletado. C++ descarga hasta 34 MB con el soporte de excepciones y Java, unos 25 MB. En Linux con Bubblewrap, C++ y Java usan tus compiladores instalados cuando están disponibles. Dojo verifica cada descarga y la guarda para practicar sin conexión. En **Ajustes → Lenguajes** puedes ver cuánto ocupan las cachés y eliminarlas. Puedes leer las lecciones de Rust en los tres sistemas y [ejecutar los retos de Rust en Windows x64 y Linux](INSTALL.es.md#retos-de-rust).

La primera vez que abres Dojo, un recorrido corto te enseña las partes principales. Puedes volver a abrirlo desde **?** y activar o desactivar ahí los pétalos y la niebla.
## Practicar en tu editor

Abre **Ajustes → Conectar terminal** en Dojo y ejecuta `dojo bajar <id-reto> [carpeta-padre]`. Abre la carpeta descargada en tu editor y ejecuta `dojo probar` desde allí, o pásale la carpeta como argumento. En Linux con Bubblewrap y `prlimit`, las pruebas pueden ejecutarse sin abrir Dojo. En Windows y macOS, deja Dojo abierto para ejecutar los casos con sus ejecutores de lenguaje. Dojo guarda el progreso cuando pasan todos los casos y la app está abierta. [Instalar el comando](INSTALL.es.md#comando-de-terminal).

## Importar tu libro

Elige **Nueva ruta → Desde un libro**. EPUB sin DRM, Markdown, HTML y los ZIP de Markdown o HTML se importan en local en Windows, macOS y Linux sin IA. EPUB sigue el índice y el orden de lectura. En Markdown usa `#` para capítulos y `##` para secciones. En HTML usa `h1` y `h2`. Pulsa **Leer** en el mapa para abrir el capítulo y elegir una sección.

Si eliges un lenguaje de programación, **Crear retos de los ejercicios del libro** en el mapa permite adaptar los ejercicios del capítulo. Dojo envía los extractos al proveedor de IA que configuraste cuando confirmas. Los ejercicios validados aparecen como **Del libro**. Los retos de práctica adicional aparecen como **Generado**. Crear retos de ambos tipos requiere Linux con Bubblewrap operativo.

En Windows, macOS y Linux, el [lector de PDF descargable](INSTALL.es.md#importar-pdf-y-generar-retos) usa PDF.js para extraer el texto seleccionable y los marcadores en tu equipo. El proveedor de IA que configures genera la ruta a partir del índice y fragmentos del libro. Los marcadores del PDF permiten saltar a los capítulos desde el mapa. Si tienes un DOCX, MOBI, AZW3 o Kindle sin DRM, conviértelo a EPUB con Calibre.

## Privacidad y seguridad

Tu progreso, los borradores de código, tu perfil y los libros que importes se guardan en tu equipo. Con la IA apagada, las lecciones y la práctica funcionan en local. Python se ejecuta en un entorno aislado del navegador. Rust, C++, Java y la validación del código generado usan Bubblewrap en Linux. La API de Dojo sólo escucha en tu equipo.

Dojo consulta GitHub al abrir para buscar actualizaciones. Puedes desactivar la comprobación en el panel de ayuda `?`. Las actualizaciones de escritorio llevan firma y el modo navegador enlaza a Releases cuando hay una versión nueva.

Cuando usas la IA, Dojo envía al proveedor elegido el contexto de la función que pediste. Las pistas y revisiones pueden incluir tu código, entradas y salidas de prueba, errores, chat reciente y la solución de referencia del reto. Al generar una ruta o un reto, Dojo puede enviar el tema, intereses del perfil, puntos débiles y fragmentos de tu libro, según la petición. Los términos del proveedor rigen el tratamiento de esas solicitudes. Consulta la [política de seguridad](SECURITY.md) para más detalles.

## Política de firma de código

Las versiones de Windows todavía no están firmadas. Dojo piensa pedir a [SignPath Foundation](https://signpath.org) la firma de código gratuita para proyectos de código abierto. Cuando la acepten, las versiones firmadas dirán: Free code signing provided by [SignPath.io](https://about.signpath.io), certificate by [SignPath Foundation](https://signpath.org).

- Autores y revisores: [Joshua Garcia Nieves](https://github.com/Y0shm4st3r)
- Aprobación de firmas: [Joshua Garcia Nieves](https://github.com/Y0shm4st3r)

Cada archivo firmado lo compila GitHub Actions desde este repositorio, y cada versión se aprueba a mano antes de firmarla. Los pull requests de fuera del equipo se revisan antes de unirlos. Dojo solo se conecta a otros sistemas como se explica en [Privacidad y seguridad](#privacidad-y-seguridad).

## Apoya Dojo

Dojo es libre y gratuito. Si te ayuda a aprender, puedes apoyar su desarrollo en [Ko-fi](https://ko-fi.com/y0shm4st3r).

## Para desarrolladores

- **Modo navegador.** Con Python 3.11 o posterior y Node 22 o posterior, ejecuta `bash herramientas/descargar_vendor.sh`, compila la web con `npm ci && npm run build`, instala el proyecto en un entorno virtual con `python -m pip install ".[test]"` y ejecuta `dojo`. Usa Git Bash en Windows. La [referencia de desarrollo](docs/desarrollo.md#modo-navegador-windows-macos-y-linux) incluye los comandos de instalación.
- **Compilar la app de escritorio.** Sigue los [pasos de compilación con Tauri](docs/desarrollo.md#compilar-la-app-de-escritorio).
- **Pruebas.** Ejecuta `python -m pytest` y `node --test tests/js/*.test.mjs`. Consulta la [guía de contribución](CONTRIBUTING.md) para validar el contenido y abrir un pull request.

Dojo se distribuye bajo la [licencia MIT](LICENSE). Consulta el [inventario de terceros](THIRD_PARTY.md) para ver las licencias de las dependencias.
