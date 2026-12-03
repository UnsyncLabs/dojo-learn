<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Antes de programar

Esta unidad es para ti si nunca has escrito código. No necesitas saber nada de antemano. Al final sabrás qué es un programa, qué pasa cuando le das a ejecutar y qué hacer cuando sale un error.

## Un programa es una receta

Un **programa** es una lista de instrucciones que el ordenador sigue en orden, de arriba abajo. Es como una receta de cocina, con una diferencia importante: el ordenador la sigue al pie de la letra. No adivina lo que querías decir. Si escribes "imprime Hola" con una letra de más, imprime esa letra de más.

Este es un programa completo en Java. Escribe una línea de texto en la pantalla:

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("Hello, Dojo!");
    }
}
```

Predice antes de ejecutar: ¿qué texto aparecerá? ¿Aparecerán también las comillas?

Casi todo lo que ves ahí es el **molde**: las líneas que rodean tu código en todos los programas de esta ruta. Tu instrucción es la del medio, `System.out.println("Hello, Dojo!");`. En la unidad 1 verás qué significa cada parte del molde.

## Qué hace el compilador

Tú escribes texto que una persona puede leer. El ordenador no entiende ese texto directamente. Antes de ejecutar, un programa llamado **compilador** (en Java se llama `javac`) lee tu código entero y lo traduce a un formato que la máquina de Java sí sabe ejecutar.

El compilador también revisa tu código. Si encuentra algo que no sigue las reglas de Java, se niega a traducirlo y te dice dónde está el problema. Eso es un **error de compilación**: tu programa no llega a ejecutarse.

En Dojo no tienes que llamar al compilador a mano. Cuando pulsas ejecutar, Dojo compila y, si todo va bien, ejecuta.

## Salida y entrada

La **salida** es lo que tu programa escribe en la pantalla. En Java la produces con `System.out.println(...)`.

La **entrada** es lo que el programa recibe desde fuera mientras se ejecuta, por ejemplo un número que escribe el usuario. En Dojo hay una caja de entrada: cada línea que pongas ahí es una línea que el programa puede leer.

Este programa lee un número entero y lo vuelve a escribir. Necesita entrada: escribe `42` en la caja de entrada antes de ejecutarlo.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int number = in.nextInt();
        System.out.println(number);
    }
}
```

Predice antes de ejecutar: si cambias la entrada a `7`, ¿qué se imprime?

No te preocupes por `Scanner` todavía. Lo verás con calma en la unidad 3. Por ahora basta con saber que `in.nextInt()` lee el siguiente número de la entrada.

## Qué es un error y cómo leerlo

Un **error** es un aviso de que algo no está bien. Equivocarse es normal: los programadores con años de experiencia ven errores todos los días. Lo importante es leer el mensaje, porque casi siempre te dice dónde mirar.

Mira este programa. Le falta el punto y coma al final de la instrucción:

```java
public class Main {
    public static void main(String[] args) {
        System.out.println("Hi")
    }
}
```

El compilador responde esto:

```
Main.java:3: error: ';' expected
        System.out.println("Hi")
                                ^
1 error
```

Léelo línea por línea:

1. `Main.java:3` es el archivo y el número de línea. El problema está en la línea 3.
2. `error: ';' expected` es la descripción: el compilador esperaba un `;` y no lo encontró.
3. La siguiente línea copia tu código.
4. El `^` señala la posición exacta donde el compilador se dio cuenta.
5. `1 error` es el total de errores.

La solución es añadir `;` donde apunta el `^`. Si hay varios errores, arregla siempre el primero y vuelve a ejecutar: a veces un solo fallo provoca varios mensajes.

También hay errores que aparecen durante la ejecución, cuando el código ya compiló. Por ejemplo, si el programa espera un número y escribes `abc`, verás `java.util.InputMismatchException`. Busca siempre la línea que dice `at Main.main(Main.java:6)`: el número final es la línea de tu código donde ocurrió.

## Cómo usar Dojo

Cada unidad sigue el mismo camino:

1. **Lee** la lección. Es corta a propósito.
2. **Ejecuta** cada ejemplo. Antes de pulsar, haz la predicción que te propone el texto. Si fallas, mejor: ahí aprendes.
3. **Cambia** el ejemplo. Toca un número o un texto y vuelve a ejecutar.
4. **Practica** con los retos de la unidad. Cada reto trae un código inicial con pasos numerados en comentarios.
5. **Pide una pista** si te atascas. Las pistas van de menos a más y nunca te dan la solución entera.

Tu salida debe coincidir exactamente con la que pide el reto: mismas palabras, mismas mayúsculas, mismos espacios. El ordenador compara letra por letra.

## Errores típicos

- Olvidar el `;` al final de una instrucción: `error: ';' expected`. Añádelo donde apunta el `^`.
- Escribir `system` en minúscula: `error: package system does not exist`. Java distingue mayúsculas y minúsculas; se escribe `System`.
- Olvidar cerrar las comillas: `error: unclosed string literal`. Cada texto empieza y termina con `"`.

## Palabras nuevas

- **Programa**: lista de instrucciones que el ordenador sigue en orden.
- **Instrucción**: una orden concreta, como `System.out.println("Hi");`.
- **Compilador**: programa que revisa tu código y lo traduce para que se pueda ejecutar. En Java es `javac`.
- **Error de compilación**: problema que el compilador encuentra antes de ejecutar.
- **Salida**: lo que el programa escribe en pantalla.
- **Entrada**: los datos que el programa lee mientras se ejecuta.
- **Molde**: las líneas fijas que rodean tu código en cada programa.
