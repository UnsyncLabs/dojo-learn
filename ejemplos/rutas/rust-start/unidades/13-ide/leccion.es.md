<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Programar fuera de Dojo

En la unidad 12 escribiste programas que leen texto y producen un resultado. Ahora vas a compilar y ejecutar un programa de Rust en tu equipo. Usarás VS Code como IDE, un editor que reúne tus archivos, una terminal y un depurador. Con el depurador puedes pausar el programa y comprobar los valores que tiene en ese momento.

## 1. Instala VS Code y Rust

- **Windows.** Ejecuta el instalador de usuario de VS Code. En la página de Rust descarga y ejecuta `rustup-init.exe`. Si Rustup te pide herramientas de Microsoft, instala **Build Tools for Visual Studio** con la carga de trabajo **Desktop development with C++** y su Windows SDK. Rust las usa para enlazar el ejecutable.
- **macOS.** Instala VS Code en **Aplicaciones**. Ejecuta `xcode-select --install` en Terminal para instalar las herramientas de desarrollo. Luego sigue el comando de instalación de Rustup que ofrece la página de Rust.
- **Linux.** Instala el paquete de VS Code de tu distribución. Necesitas las herramientas de compilación del sistema. En Ubuntu o Debian, usa `sudo apt install build-essential`. Sigue después las instrucciones de Rustup de la página de Rust.

Cierra y vuelve a abrir VS Code después de instalar. Rustup instala Cargo, que prepara, compila y ejecuta proyectos de Rust.

Abre estas direcciones en tu navegador.

- **Descargar VS Code.** `https://code.visualstudio.com/download`
- **Instalar Rust.** `https://rust-lang.org/tools/install/`
- **Descargar Build Tools.** `https://visualstudio.microsoft.com/downloads/`

## 2. Abre una carpeta y prepara el archivo

Busca `rust-lang.rust-analyzer` en **Extensiones / Extensions** e instala **rust-analyzer**, publicado por The Rust Programming Language. Para depurar instala además **C/C++** de Microsoft en Windows, o **CodeLLDB** (`vadimcn.vscode-lldb`) en macOS o Linux.

Crea la carpeta `dojo-rust` en Documentos y selecciónala en **Archivo > Abrir carpeta / File > Open Folder**. Abre **Terminal > Nueva terminal / New Terminal** y escribe `rustc --version` y `cargo --version`. Ambas órdenes deben mostrar una versión. En esa misma terminal, crea el proyecto con `cargo init --bin --edition 2024 .`. El punto indica la carpeta actual y Cargo crea `Cargo.toml` y `src/main.rs`. Abre `src/main.rs` en el explorador, reemplaza su contenido y guarda.

```rust run
fn main() {
    let price = 5;
    let quantity = 3;
    let total = price * quantity;
    println!("{total}");
}
```

Predice antes de ejecutar cuánto vale `total` y cuándo aparece el resultado.

## 3. Compila y ejecuta en la terminal integrada

- **Windows, PowerShell.** Ejecuta `cargo run`.
- **macOS.** Ejecuta `cargo run`.
- **Linux.** Ejecuta `cargo run`.

Cargo lee `Cargo.toml`, compila el programa y lo inicia. Después de los mensajes de Cargo, verás `15` en una línea propia. Si Cargo no encuentra `Cargo.toml`, vuelve a abrir la terminal desde la carpeta `dojo-rust`.

## 4. Depura paso a paso

En la configuración de VS Code activa **Debug: Allow Breakpoints Everywhere** si el margen de Rust no acepta puntos de interrupción. Haz clic en el margen junto a `let total = price * quantity;`. El punto rojo indica la línea donde se detendrá el programa. Pulsa **Debug** encima de `fn main()`. También puedes buscar **Rust Analyzer: Debug** en la paleta de comandos.

Cuando el programa se detenga, busca `price` y `quantity` en **Variables**. Pulsa **Step Over** (F10) para ejecutar esa línea y detenerte en la siguiente. Ahora comprueba que `total` vale `15`. Pulsa **Continue** (F5) y mira la salida.

## 5. Errores típicos

Cambia `println!("{total}");` por `println!("{totl}");` y guarda. Abre **Ver > Problemas / View > Problems** y selecciona el error de `main.rs`. El mensaje de Rust en la terminal incluye `error[E0425]` (cannot find value `totl` in this scope). El archivo y la línea te llevan al nombre que el compilador no reconoce. Compara `totl` con la declaración de `total`, corrige el nombre y vuelve a ejecutar `cargo run`.

## 6. Rehaz un reto de la ruta

Abre «Cuántas líneas llegaron» (`rs-12-line-count`) de la unidad 12. Copia el código inicial a `src/main.rs` y completa el reto. Guarda un archivo `input.txt` en la raíz del proyecto con exactamente dos líneas, `apple` y `pear`. Desde PowerShell ejecuta `Get-Content input.txt | cargo run`. En macOS o Linux ejecuta `cargo run < input.txt`. Ambas órdenes envían el contenido a la entrada del programa y la cierran al final. Debes ver `2`. Prueba otra vez con el archivo vacío y comprueba que sale `0`.

## 7. Comprueba tu trabajo

Marca estas casillas en tus apuntes cuando completes cada acción.

- [ ] Compilé y ejecuté mi proyecto desde la terminal.
- [ ] Detuve el programa y comprobé el valor de una variable.
- [ ] Localicé un error desde Problemas y probé dos entradas del reto.

## Palabras nuevas

- **Cargo**. Herramienta de Rust que organiza y construye proyectos.
- **Punto de interrupción**. Marca que indica dónde debe pausar el depurador.
