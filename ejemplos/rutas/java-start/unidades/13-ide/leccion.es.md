<!--
SPDX-License-Identifier: MIT
Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
-->

# Programar fuera de Dojo

Ahora vas a ejecutar Java 21 en tu equipo. Usarás VS Code como IDE, un editor que reúne el explorador de archivos, la terminal y el depurador en una ventana. El JDK es el kit de desarrollo de Java. Incluye `javac` para compilar el código y `java` para ejecutar el resultado.

## 1. Instala VS Code y el JDK

- **Windows.** Descarga y ejecuta el instalador de usuario de VS Code. En la página de Eclipse Adoptium elige **JDK 21**, Windows y la arquitectura de tu equipo. Abre el instalador `.msi` y habilita la opción para agregar Java a PATH, la lista de carpetas donde la terminal busca comandos.
- **macOS.** Mueve VS Code a **Aplicaciones**. Descarga el `.pkg` de Temurin JDK 21 para Apple Silicon o Intel, según tu Mac, y ejecútalo.
- **Linux.** Instala el paquete de VS Code para tu distribución. Instala un **JDK 21** desde el gestor de paquetes si está disponible. En Ubuntu 24.04, por ejemplo, usa `sudo apt install openjdk-21-jdk`. Adoptium también ofrece paquetes para Linux y sus instrucciones de instalación.

Cierra y vuelve a abrir VS Code tras instalar el JDK. Si tienes varios JDK, comprueba que la terminal y el editor usan Java 21.

Abre estas direcciones en tu navegador.

- **Descargar VS Code.** `https://code.visualstudio.com/download`
- **Descargar Temurin JDK 21.** `https://adoptium.net/temurin/releases?version=21`

## 2. Abre una carpeta y crea el archivo

Abre **Extensiones / Extensions**, busca `vscjava.vscode-java-pack` e instala **Extension Pack for Java**, de Microsoft. Incluye la extensión de lenguaje de Red Hat y el depurador de Java de Microsoft. Si VS Code te pide elegir un JDK para la carpeta, abre **Java: Configure Java Runtime** desde la paleta de comandos y elige Java 21 para los archivos sin proyecto.

Crea la carpeta `dojo-java` en Documentos y selecciónala con **Archivo > Abrir carpeta / File > Open Folder**. Usa **Nuevo archivo / New File** en el explorador. Escribe `Main.java`, con la M mayúscula para que coincida con el nombre de la clase pública. Guarda este código.

```java run
public class Main {
    public static void main(String[] args) {
        int price = 5;
        int quantity = 3;
        int total = price * quantity;
        System.out.println(total);
    }
}
```

Predice antes de ejecutar qué número aparecerá y qué línea lo calcula.

## 3. Compila y ejecuta desde la terminal integrada

Abre **Terminal > Nueva terminal / New Terminal**. Escribe `javac -version` y `java -version`. Busca `21` en ambos resultados. Si falta `javac`, comprueba que instalaste un JDK y que la terminal encuentra su carpeta `bin`.

- **Windows, PowerShell.** Compila con `javac Main.java` y ejecuta con `java -cp . Main`.
- **macOS.** Compila con `javac Main.java` y ejecuta con `java -cp . Main`.
- **Linux.** Compila con `javac Main.java` y ejecuta con `java -cp . Main`.

El compilador genera `Main.class`. La opción `-cp .` le dice a Java que busque la clase compilada en la carpeta actual. Deberías ver `15`.

## 4. Depura una línea a la vez

Haz clic en el margen junto a `int total = price * quantity;` para poner un punto de interrupción. Cuando aparezca **Run | Debug** encima de `main`, pulsa **Debug**. El programa se detiene antes de la multiplicación. Mira `price` y `quantity` en **Variables**. Pulsa **Step Over** (F10) para ejecutar esa línea y busca `total` con valor `15` al llegar a la línea siguiente. Pulsa **Continuar / Continue** (F5) para imprimirlo.

## 5. Errores típicos

Elimina el punto y coma de `System.out.println(total);` y guarda. Abre **Ver > Problemas / View > Problems** y pulsa el mensaje de `Main.java`. Compila también en la terminal. `javac` indica `error: ';' expected` y coloca un signo `^` donde detectó el error. Devuelve el punto y coma, guarda y compila de nuevo. Comprueba el resultado después de que `javac` termine sin errores.

## 6. Rehaz un reto de la ruta

Abre «Paso 1: nota en letras» (`java-12-letters`) de la unidad 12. Copia su código inicial a `Main.java` y completa el programa. Compila y ejecuta desde la terminal. Escribe `90` y pulsa Enter. Debe salir `A`. Repite con `89` y verifica que imprime `B`. Si ambas entradas dan la misma letra, pon un punto de interrupción en la condición que decide entre las dos.

## 7. Comprueba tu trabajo

Marca estas casillas en tus apuntes cuando completes cada acción.

- [ ] Compilé y ejecuté mi clase desde la terminal.
- [ ] Detuve el programa y vi el resultado de una asignación.
- [ ] Abrí un error desde Problemas y comprobé dos notas vecinas.

## Palabras nuevas

- **JDK**. Kit de herramientas para desarrollar y ejecutar programas en Java.
- **Punto de interrupción**. Marca donde el depurador pausa el programa.
