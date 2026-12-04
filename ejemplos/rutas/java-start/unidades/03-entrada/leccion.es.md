<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Leer la entrada

Un programa que siempre imprime lo mismo sirve de poco. Con la **entrada** el mismo programa trabaja con datos distintos cada vez. En Java la forma más sencilla de leerla es `Scanner`.

## Preparar el Scanner

Para leer necesitas tres cosas: una línea `import` arriba del todo, crear el `Scanner` y pedirle datos.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int age = in.nextInt();
        System.out.println(age + 1);
    }
}
```

Este ejemplo necesita entrada: escribe `18` en la caja de entrada.

Predice antes de ejecutar: ¿qué número sale?

- `import java.util.Scanner;` le dice a Java dónde está `Scanner`. Un **import** trae una herramienta de la biblioteca de Java.
- `Scanner in = new Scanner(System.in);` crea un lector llamado `in` conectado a la entrada (`System.in`). Tómalo como parte del molde: qué es `new` y qué es un objeto lo verás en la unidad 9.
- `in.nextInt()` lee el siguiente número entero.

## Leer números

`nextInt()` lee un `int` y `nextDouble()` lee un `double` (escribe los decimales con punto, como `2.5`). Los dos se saltan los espacios y los saltos de línea que haya delante, así que da igual si los números vienen en la misma línea o en líneas distintas.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int quantity = in.nextInt();
        double price = in.nextDouble();
        System.out.println(quantity * price);
    }
}
```

Este ejemplo necesita entrada: escribe `3 2.5` en una sola línea.

Predice antes de ejecutar: ¿qué imprime? ¿Cambia algo si pones `3` y `2.5` en dos líneas?

## Leer texto: next y nextLine

- `next()` lee una sola **palabra**: se para en el primer espacio.
- `nextLine()` lee la **línea entera**, con espacios, hasta el salto de línea.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        String first = in.next();
        String rest = in.nextLine();
        System.out.println(first);
        System.out.println(rest);
    }
}
```

Este ejemplo necesita entrada: escribe `Ana Maria Lopez` en una línea.

Predice antes de ejecutar: ¿qué guarda `first`? ¿Y `rest`? Fíjate en el espacio del principio.

Si el dato puede tener espacios, como un nombre completo, usa `nextLine()`.

## La trampa de nextLine después de nextInt

Esta es la confusión más típica con `Scanner`. Cuando escribes `20` y pulsas Intro, la entrada contiene `20` y un salto de línea. `nextInt()` se lleva el `20`, pero **deja el salto de línea** sin leer. El siguiente `nextLine()` lee lo que queda de esa línea: nada. Devuelve un texto vacío.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int age = in.nextInt();
        String name = in.nextLine();
        System.out.println("[" + name + "] " + age);
    }
}
```

Este ejemplo necesita entrada: escribe `20` en la primera línea y `Ana Lopez` en la segunda.

Predice antes de ejecutar: ¿qué hay entre los corchetes?

La solución es gastar un `nextLine()` extra justo después de `nextInt()`, para terminar esa línea:

```java
int age = in.nextInt();
in.nextLine();               // finish the line of the number
String name = in.nextLine(); // now this reads Ana Lopez
```

## Errores típicos

Olvidar el `import`:

```
Main.java:3: error: cannot find symbol
        Scanner in = new Scanner(System.in);
        ^
  symbol:   class Scanner
  location: class Main
```

Java no sabe qué es `Scanner`. Añade `import java.util.Scanner;` en la primera línea.

Escribir texto cuando el programa espera un número:

```
Exception in thread "main" java.util.InputMismatchException
	at java.base/java.util.Scanner.nextInt(Scanner.java:2221)
	at Main.main(Main.java:6)
```

`nextInt()` encontró algo que no es un entero. La línea que te importa es la de `Main.java:6`: ahí estaba la lectura.

Leer más datos de los que hay:

```
Exception in thread "main" java.util.NoSuchElementException
	at Main.main(Main.java:6)
```

El programa pidió un dato, pero la entrada ya se había acabado. Revisa cuántas lecturas haces y cuántas líneas hay en la caja de entrada.

## Palabras nuevas

- **Entrada**: los datos que el programa lee mientras se ejecuta.
- **import**: línea que trae una herramienta de la biblioteca de Java, como `Scanner`.
- **Scanner**: el lector que usamos para la entrada.
- **nextInt / nextDouble**: leen el siguiente número entero o decimal.
- **next**: lee una palabra.
- **nextLine**: lee el resto de la línea actual, con espacios.
- **Salto de línea**: el carácter invisible que se añade al pulsar Intro.
