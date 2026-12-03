<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Tu primer programa

En esta unidad aprendes a escribir texto en la consola. La **consola** es la zona donde aparece lo que imprime tu programa. Es la herramienta que usarás en todos los retos para ver qué hace tu código.

## El molde

Todo programa de esta ruta empieza igual:

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("Hi");
    }
}
```

Predice antes de ejecutar: ¿cuántas líneas aparecerán en la consola?

Esto es el molde que siempre escribimos. Todavía no hace falta entenderlo entero, pero sí saber qué es cada trozo:

- `public class Main { ... }` es la caja que contiene tu programa. En Java todo el código vive dentro de una **clase**, y en Dojo la clase se llama siempre `Main`. Las clases se explican en la unidad 9.
- `public static void main(String[] args) { ... }` es la puerta de entrada. Java empieza a ejecutar por la primera línea dentro de `main` y sigue hacia abajo. La palabra `static` y la idea de método se explican en la unidad 6.
- Las llaves `{` y `}` marcan dónde empieza y dónde acaba cada bloque. Cada `{` necesita su `}`.

Tu código va dentro de `main`. El resto lo copias tal cual.

## println escribe una línea

`System.out.println(...)` escribe lo que pongas entre paréntesis y después salta a la línea siguiente. El texto va entre comillas dobles. Un texto entre comillas se llama **cadena** (en inglés, *string*). Las comillas no se imprimen. Cada instrucción termina con `;`.

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("Ticket");
        System.out.println("Row 5");
        System.out.println();
        System.out.println("Seat 12");
    }
}
```

Predice antes de ejecutar: ¿qué hace `System.out.println()` sin nada dentro? ¿Cuántas líneas ocupa la salida?

## print se queda en la misma línea

`System.out.print(...)` escribe el texto pero **no** salta de línea. Lo siguiente que imprimas aparece justo detrás, sin espacio.

```java run
public class Main {
    public static void main(String[] args) {
        System.out.print("Loading");
        System.out.print("...");
        System.out.println("done");
        System.out.println("Ready");
    }
}
```

Predice antes de ejecutar: ¿en qué línea aparece `done`? ¿Y `Ready`?

## Caracteres especiales

Algunos caracteres no se pueden escribir tal cual dentro de una cadena. Para ellos se usa una **secuencia de escape**: una barra invertida `\` seguida de otro carácter.

- `\"` imprime unas comillas dobles.
- `\\` imprime una barra invertida.
- `\n` salta de línea en medio del texto.

```java run
public class Main {
    public static void main(String[] args) {
        System.out.println("She said \"hi\"");
        System.out.println("C:\\dojo");
        System.out.println("one\ntwo");
    }
}
```

Predice antes de ejecutar: ¿cuántas barras invertidas verás en la segunda línea? ¿En cuántas líneas sale `one` y `two`?

## Comentarios

Un **comentario** es una nota para personas. Java la ignora al compilar. `//` convierte en comentario el resto de la línea. `/* ... */` puede ocupar varias líneas.

```java run
public class Main {
    public static void main(String[] args) {
        // This line is ignored
        System.out.println("A"); // a note after the code
        /* This block
           is ignored too */
        // System.out.println("B");
        System.out.println("C");
    }
}
```

Predice antes de ejecutar: ¿se imprime `B`?

Comentar una línea es un truco útil: la desactivas sin borrarla.

## Errores típicos

Si cambias el nombre de la clase, por ejemplo `public class Hello`, Java protesta:

```
Main.java:1: error: class Hello is public, should be declared in a file named Hello.java
public class Hello {
       ^
```

Significa que el nombre de la clase pública debe coincidir con el del archivo. En Dojo el archivo es `Main.java`, así que la clase se llama `Main`.

Si te olvidas de cerrar una llave:

```
Main.java:5: error: reached end of file while parsing
}
 ^
```

El compilador llegó al final del archivo esperando más código. Cuenta tus `{` y tus `}`: debe haber el mismo número.

Si escribes `System.out.printn("Hi");`:

```
Main.java:3: error: cannot find symbol
        System.out.printn("Hi");
                  ^
  symbol:   method printn(String)
```

`cannot find symbol` quiere decir "no conozco ese nombre". Revisa la ortografía letra por letra.

## Palabras nuevas

- **Consola**: la zona donde aparece la salida de tu programa.
- **Clase**: la caja que contiene el código en Java. La nuestra se llama `Main`.
- **main**: el punto donde Java empieza a ejecutar.
- **Cadena (String)**: un texto entre comillas dobles, como `"Hi"`.
- **println / print**: escriben texto; `println` salta de línea al final y `print` no.
- **Secuencia de escape**: `\` seguida de un carácter, como `\n` o `\"`.
- **Comentario**: nota que Java ignora, con `//` o `/* ... */`.
