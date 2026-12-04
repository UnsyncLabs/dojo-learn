<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Programar fuera de Dojo

Vas a escribir un archivo C++ en tu equipo, compilarlo y comprobar sus variables mientras corre. VS Code te servirá de IDE, un editor con explorador de archivos, terminal y depurador en la misma ventana. El compilador traduce tu archivo de texto a un programa ejecutable. Cada sistema necesita su propio compilador.

## 1. Instala el editor y las herramientas de C++

- **Windows.** Ejecuta el instalador de usuario de VS Code. Instala también **Build Tools for Visual Studio**. En el instalador de Microsoft elige **Desktop development with C++** y conserva el compilador MSVC y el Windows SDK de esa carga de trabajo.
- **macOS.** Mueve VS Code a **Aplicaciones**. Abre Terminal y ejecuta `xcode-select --install`. El instalador prepara las herramientas de Apple, que incluyen Clang para compilar y LLDB para depurar.
- **Linux.** Usa el paquete de VS Code de tu distribución. En Ubuntu o Debian, ejecuta `sudo apt install build-essential gdb` para instalar GCC, que incluye `g++`, y el depurador GDB. En otras distribuciones, instala los paquetes equivalentes.

Abre estas direcciones en tu navegador.

- **Descargar VS Code.** `https://code.visualstudio.com/download`
- **Descargar Build Tools.** `https://visualstudio.microsoft.com/downloads/`
- **Guía de MSVC para VS Code.** `https://code.visualstudio.com/docs/cpp/config-msvc`

## 2. Abre una carpeta y crea el archivo

Crea una carpeta llamada `dojo-cpp` dentro de Documentos. En Windows cierra las ventanas de VS Code. Busca **Developer PowerShell for VS** en Inicio y ábrelo. Cambia a tu carpeta con `Set-Location "RUTA_DE_TU_CARPETA"`, usando la ruta completa, y ejecuta `code .`. Así VS Code hereda los comandos del compilador. Si `code` no aparece, comprueba que el instalador de VS Code añadió el editor a PATH y vuelve a abrir Developer PowerShell. En macOS o Linux, abre la carpeta con **Archivo > Abrir carpeta / File > Open Folder**.

En **Extensiones / Extensions**, instala **C/C++** (`ms-vscode.cpptools`), de Microsoft. En el explorador pulsa **Nuevo archivo / New File**, llámalo `main.cpp` y guarda este programa.

```cpp run
#include <iostream>

int main() {
    int price = 5;
    int quantity = 3;
    int total = price * quantity;
    std::cout << total << '\n';
}
```

Predice antes de ejecutar qué número aparecerá y qué operación lo produce.

## 3. Compila y ejecuta en la terminal integrada

Abre **Terminal > Nueva terminal / New Terminal**. En Windows usa el perfil PowerShell dentro del VS Code que abriste desde Developer PowerShell. Ejecuta las dos órdenes de tu sistema, en ese orden.

- **Windows, PowerShell.** Compila con `cl /std:c++17 /EHsc /Zi main.cpp /Fe:main.exe` y ejecuta con `.\main.exe`.
- **macOS.** Compila con `clang++ -std=c++17 -g main.cpp -o main` y ejecuta con `./main`.
- **Linux.** Compila con `g++ -std=c++17 -g main.cpp -o main` y ejecuta con `./main`.

La primera orden crea el ejecutable. `/Zi` y `-g` añaden datos de depuración para relacionar el ejecutable con las líneas del código. La segunda orden inicia el programa. Debe salir `15`.

## 4. Detente en una línea y lee las variables

Con `main.cpp` abierto, haz clic en el margen a la izquierda de `int total = price * quantity;`. Ese punto rojo es un *breakpoint* o punto de interrupción. Abre el menú de la flecha en la esquina superior del editor y elige **Debug C/C++ File**. Si aparece una lista, selecciona el compilador de tu sistema (**cl.exe**, **clang++** o **g++**) con la opción de compilar y depurar el archivo activo.

Cuando se detenga, mira `price` y `quantity` en **Variables**. Pulsa **Step Over** (F10) para avanzar una línea y observa `total`. Pulsa **Continue** (F5) para dejar que termine.

## 5. Errores típicos

En la línea de salida cambia `total` por `totl` y guarda. Abre **Ver > Problemas / View > Problems** y selecciona el diagnóstico para saltar al nombre. Con GCC, al volver a compilar en la terminal aparece `error: ‘totl’ was not declared in this scope`. La redacción cambia con el compilador. Busca el primer error, localiza su línea y compara el nombre con la declaración. Corrígelo y compila de nuevo antes de ejecutar.

## 6. Rehaz un reto de la ruta

Abre «Paso 1: la letra» (`cpp-12-letters`) de la unidad 12 y copia su código inicial en `main.cpp`. Completa la función y compila otra vez. Después de ejecutar, escribe `2`, `90` y `49`, cada número en su propia línea. Debes ver `90 A` y `49 F`. Si uno falla, pausa dentro de `letterFor` y comprueba qué valor recibe la función y qué condición se cumple.

## 7. Comprueba tu trabajo

Marca estas casillas en tus apuntes cuando completes cada acción.

- [ ] Compilé y ejecuté desde la terminal integrada.
- [ ] Avancé una línea en el depurador y vi el valor de `total`.
- [ ] Abrí un error desde Problemas y probé los límites del reto.

## Palabras nuevas

- **Ejecutable**. Archivo compilado que el sistema puede iniciar.
- **Punto de interrupción**. Marca donde el depurador detiene el programa.
