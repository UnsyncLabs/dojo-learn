<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Programar fuera de Dojo

Ya sabes escribir programas en Python. Ahora vas a guardar uno en tu equipo, ejecutarlo desde una terminal y detenerlo justo antes de que imprima el resultado. Usarás Visual Studio Code (VS Code) como IDE, un editor que reúne archivos, terminal y depurador en una ventana. Python ejecutará el código con su intérprete, que se instala por separado.

## 1. Instala el editor y Python

- **Windows.** Descarga el instalador de usuario de VS Code y ejecútalo. Desde Python.org, instala Python 3 estable con el método recomendado para Windows. Si usas el instalador clásico y aparece **Add Python to PATH**, marca esa opción. Cierra y vuelve a abrir VS Code después de instalar Python para que detecte los comandos nuevos.
- **macOS.** Descarga VS Code para tu Mac y mueve la aplicación a **Aplicaciones**. Descarga el instalador de Python 3 para macOS y ábrelo. Si tienes varias instalaciones, comprueba qué versión invoca `python3`.
- **Linux.** Descarga el paquete de VS Code para tu distribución. En Ubuntu o Debian puedes abrir el archivo `.deb` con el instalador de software. Python 3 suele venir instalado. Si falta en Ubuntu o Debian, instálalo con `sudo apt install python3`.

Abre estas direcciones en tu navegador.

- **Descargar VS Code.** `https://code.visualstudio.com/download`
- **Descargar Python.** `https://www.python.org/downloads/`

## 2. Abre una carpeta y crea el archivo

Abre **Extensiones / Extensions** en la barra lateral. Busca `ms-python.python` e instala **Python**, de Microsoft. Para depurar también necesitas **Python Debugger** (`ms-python.debugpy`), de Microsoft. Instálalo si no apareció junto con la extensión de Python.

Crea una carpeta llamada `dojo-python` en Documentos. Elige **Archivo > Abrir carpeta / File > Open Folder** y selecciona esa carpeta. En el explorador de VS Code, pulsa **Nuevo archivo / New File**, llámalo `total.py` y guarda este código.

```python run
price = 5
quantity = 3
total = price * quantity
print(total)
```

Predice antes de ejecutar qué número verás y en qué línea se calcula. Guardar el archivo hace que la terminal pueda ejecutar los cambios que acabas de escribir.

## 3. Ejecuta el programa en la terminal integrada

Abre **Terminal > Nueva terminal / New Terminal**. La terminal acepta comandos escritos y se abre en la carpeta del proyecto. Si acabas de instalar Python, abre una terminal nueva antes de comprobar la versión.

- **Windows, PowerShell.** Comprueba la versión con `py --version` y ejecuta con `py total.py`.
- **macOS.** Comprueba la versión con `python3 --version` y ejecuta con `python3 total.py`.
- **Linux.** Comprueba la versión con `python3 --version` y ejecuta con `python3 total.py`.

Deberías ver `15`. Si aparece un error de archivo inexistente, usa `Get-Location` en PowerShell o `pwd` en macOS y Linux para comprobar en qué carpeta estás.

## 4. Detén el programa y mira las variables

Abre la paleta de comandos desde **Ver / View** y ejecuta **Python: Select Interpreter**. Elige la instalación de Python 3 que acabas de comprobar. Haz clic en el margen izquierdo de la línea `total = price * quantity`. El punto rojo es un punto de interrupción, o *breakpoint*. Indica dónde debe detenerse el depurador antes de ejecutar una línea.

Con `total.py` abierto, pulsa **F5**. Si se te pregunta, elige **Python Debugger** y luego **Python File**. En **Variables** verás `price` con valor `5` y `quantity` con valor `3`. Pulsa **Step Over** (F10) para ejecutar la multiplicación y detenerte en `print(total)`. Comprueba que `total` vale `15`. Pulsa **Continuar / Continue** (F5) para imprimirlo.

## 5. Errores típicos

Borra el paréntesis final de `print(total)` y guarda. Abre **Ver > Problemas / View > Problems** y pulsa el diagnóstico de `total.py`. El editor salta a la línea señalada. Si ejecutas el archivo en la terminal, Python muestra `SyntaxError: '(' was never closed`. Lee el nombre del archivo, la línea y el mensaje. Restaura el paréntesis, guarda y verifica que el error desaparece y vuelve a salir `15`.

## 6. Rehaz un reto de la ruta

Abre «Valida un lote» (`py-12-inventory-row`) de la unidad 12. Copia el código inicial a `inventory.py`, resuelve el reto y ejecuta `py inventory.py` en Windows o `python3 inventory.py` en macOS y Linux. Escribe `A:3` y pulsa Enter. Compara el resultado con el enunciado. Corre el programa otra vez con una línea vacía y comprueba que imprime `0`. Si falla un caso, coloca un punto de interrupción después de leer la entrada y mira qué contiene la variable.

## 7. Comprueba tu trabajo

Marca estas casillas en tus apuntes cuando completes cada acción.

- [ ] Ejecuté un archivo desde mi carpeta y vi el resultado en la terminal.
- [ ] Detuve el programa, avancé una línea y vi cambiar una variable.
- [ ] Abrí un error desde Problemas y probé dos entradas del reto.

## Palabras nuevas

- **Intérprete**. Programa que lee y ejecuta el código Python.
- **Depurador**. Herramienta para pausar el programa y examinar su estado.
