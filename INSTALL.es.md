<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Instalar Dojo

[Read in English](INSTALL.md) · [README de Dojo](README.es.md)

Los borradores sin enviar y el chat pueden perderse al cerrar la app de escritorio. Tu progreso sí se guarda.

## Windows

1. Abre [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases), despliega **Assets** y descarga el archivo de 64 bits `-setup.exe` o el `.msi`.
2. Haz doble clic en el instalador. Si SmartScreen muestra **Windows protegió su PC**, comprueba que descargaste el archivo desde Dojo Releases. Los primeros instaladores no están firmados. Pulsa **Más información → Ejecutar de todas formas** si Windows ofrece esa opción.
3. Termina la instalación y abre **Dojo** desde el menú Inicio. Elige **Python desde cero** para empezar.

## macOS

1. Abre el menú Apple y elige **Acerca de esta Mac**. Si tu Mac tiene un chip de Apple como el M1, descarga la versión para Apple Silicon. Si tiene un procesador Intel, descarga la versión para Intel.
2. Abre [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases), despliega **Assets** y descarga el `.dmg` correspondiente.
3. Abre la imagen de disco, arrastra **Dojo** a **Aplicaciones** y ábrelo desde esa carpeta.
4. Si Gatekeeper bloquea la app sin firmar, comprueba que la descargaste desde Dojo Releases. En **Aplicaciones**, haz clic derecho en **Dojo → Abrir** y confirma si aparece esa opción. Si macOS sigue bloqueándola, intenta abrirla una vez y luego ve a **Ajustes del Sistema → Privacidad y seguridad → Abrir igualmente**, junto al aviso de Dojo, y confirma. [Guía de Apple](https://support.apple.com/es-es/102445)

## Linux

1. Abre [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases), despliega **Assets** y descarga el archivo `.AppImage` para x86-64.
2. En el gestor de archivos, haz clic derecho sobre la descarga y abre **Propiedades → Permisos**. Activa **Permitir ejecutar el archivo como programa** o la opción equivalente.
3. Haz doble clic en el AppImage. Si el sistema muestra un error de FUSE, instala el paquete de compatibilidad con FUSE que recomiende tu distribución o usa el [modo navegador](README.es.md#para-desarrolladores).

## Comando de terminal

Abre **Ajustes → Conectar terminal** en la app una vez.

- **App de escritorio en Windows.** Pulsa **Instalar el comando dojo**. Esto crea `dojo.cmd` en la carpeta WindowsApps de tu usuario. Puedes quitarlo desde el mismo panel.
- **App de escritorio en macOS.** Instala el comando si Ajustes ofrece esa opción. Si aparece un comando, cópialo y úsalo en lugar de `dojo`.
- **Código fuente o Linux.** Sigue la [instalación en modo navegador](README.es.md#para-desarrolladores) para instalar `dojo` en un entorno virtual. Si arrancas el servidor directamente con `./dojo.sh`, ajusta `DOJO_DATOS` en la terminal del cliente a la carpeta `datos` de la copia, o configura ambos con la misma carpeta de datos.

Ejecuta `dojo bajar <id-reto>` (el ID aparece después de `#reto=` en la URL del reto) y luego `dojo probar <id-reto>` desde la misma carpeta padre. Deja la app abierta para bajar los retos. En Windows y macOS deja la app abierta también al comprobar, porque el comando utiliza los ejecutores disponibles en ella. En Linux con Bubblewrap y `prlimit`, puedes comprobar sin abrir la app. Para guardar un intento que pasó con la app cerrada, abre Dojo y vuelve a comprobarlo.

La app y el comando comparten `terminal.json` en la carpeta de datos de Dojo. Mantén ese archivo en privado.

## Retos de Rust

En Linux, los retos de Rust necesitan un compilador compatible con la edición 2024 (Rust 1.85 o posterior), un enlazador del sistema, Bubblewrap y `prlimit` (de util-linux). Dojo muestra qué falta en la bienvenida. En Linux, instala las herramientas que falten con el gestor de paquetes de tu distribución. Si el compilador de tu distribución es demasiado antiguo, usa el [instalador oficial de Rust](https://www.rust-lang.org/tools/install). Vuelve a abrir Dojo después de instalarlas y pulsa **Reintentar** en el reto de Rust.

En Windows x64, Dojo ofrece descargar el compilador de Rust y la biblioteca estándar de WASI cuando los necesites (unos 100 MB). La compilación requiere que funcione el aislamiento AppContainer de Windows. Dojo ejecuta los módulos WASI resultantes en un worker del navegador. En macOS puedes leer las lecciones de Rust y guardar el progreso. Para ejecutar los retos, usa Windows x64 o Linux.

## Retos de C++ y Java

En Windows y macOS, Dojo ofrece descargar C++ y Java cuando los necesites. En Linux, Dojo usa los ejecutores nativos cuando están disponibles y ofrece las descargas en los demás casos. Los ejecutores nativos necesitan Bubblewrap y `prlimit` (util-linux). C++ usa g++ o clang++. Java requiere un JDK 17 o posterior y ejecuta una clase pública llamada `Main`.

- En Arch, ejecuta `sudo pacman -S bubblewrap util-linux gcc jdk-openjdk`
- En Debian/Ubuntu, ejecuta `sudo apt install bubblewrap util-linux g++ openjdk-17-jdk`
- En Fedora, ejecuta `sudo dnf install bubblewrap util-linux gcc-c++ java-17-openjdk-devel`

Dojo también busca Java a través de `JAVA_HOME`, el PATH, mise, SDKMAN y las rutas habituales de Temurin. Para ver qué JDK encontró, ejecuta `python herramientas/doctor.py --lang es` desde el repositorio.

## Importar EPUB, Markdown y HTML

Dojo importa EPUB sin DRM, Markdown, HTML y ZIP de Markdown o HTML en Windows, macOS y Linux. Estas importaciones no requieren herramientas adicionales ni proveedor de IA.

## Importar PDF y generar retos

Para importar un PDF en Windows, macOS o Linux, [conecta la IA](README.es.md#conectar-la-ia) y descarga el lector de PDF (unos 1.9 MB) cuando Dojo lo pida. También puedes descargarlo o eliminarlo en Ajustes. Generar retos requiere IA y aislamiento operativo en Linux. Puedes seguir las rutas incluidas sin estas herramientas adicionales.

## Actualizar Dojo

Descarga el nuevo instalador desde [Dojo Releases](https://github.com/UnsyncLabs/dojo-learn/releases). Ejecuta el instalador en Windows, sustituye la app en **Aplicaciones** en macOS o sustituye el AppImage en Linux. Tu progreso y tus libros se guardan en una carpeta local aparte.
