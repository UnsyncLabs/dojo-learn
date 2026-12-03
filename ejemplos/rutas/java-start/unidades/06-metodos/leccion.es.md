<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Métodos

Cuando un programa crece, `main` se llena de líneas y cuesta leerlo. Un **método** es un trozo de código con nombre que puedes usar (o **llamar**) tantas veces como quieras. En otros lenguajes se llaman funciones.

## Tu primer método

Un método se escribe **dentro** de la clase `Main` pero **fuera** de `main`. Para ejecutarlo, escribe su nombre seguido de paréntesis.

```java run
public class Main {
    static void line() {
        System.out.println("----------");
    }

    public static void main(String[] args) {
        line();
        System.out.println("Report");
        line();
    }
}
```

Predice antes de ejecutar: ¿cuántas líneas de guiones salen?

- `static` hace falta porque `main` también es `static`: un método `static` solo puede llamar directamente a otros `static`. Qué significa de verdad lo verás en la unidad 9, al crear tus propias clases. Por ahora, pon `static` en todos tus métodos.
- `void` quiere decir que el método no devuelve ningún valor; solo hace algo.
- `line` es el nombre. Los paréntesis vacíos indican que no recibe datos.

## Parámetros: darle datos al método

Un **parámetro** es una variable que el método recibe al ser llamado. Se declara entre los paréntesis con su tipo y su nombre. El valor que pasas al llamar se llama **argumento**.

```java run
public class Main {
    static void greet(String name, int times) {
        for (int i = 0; i < times; i++) {
            System.out.println("Hi " + name);
        }
    }

    public static void main(String[] args) {
        greet("Ana", 2);
        greet("Leo", 1);
    }
}
```

Predice antes de ejecutar: ¿cuántas líneas salen en total?

Los argumentos se asignan por **orden**: el primero va al primer parámetro y el segundo al segundo. Deben coincidir en número y en tipo.

## return: devolver un resultado

Muchas veces quieres que el método calcule algo y te lo dé. En lugar de `void`, escribes el tipo del resultado, y dentro usas `return` con el valor. `return` termina el método en ese momento.

```java run
public class Main {
    static int square(int n) {
        return n * n;
    }

    public static void main(String[] args) {
        int a = square(4);
        System.out.println(a);
        System.out.println(square(3) + square(2));
    }
}
```

Predice antes de ejecutar: ¿qué dos números salen?

La llamada `square(4)` se sustituye por lo que devuelve, `16`. Por eso puedes guardarla en una variable o usarla dentro de una cuenta.

## Métodos que deciden

Un método puede devolver un `boolean`. Así una pregunta complicada queda con un nombre fácil de leer.

```java run
public class Main {
    static boolean isAdult(int age) {
        if (age >= 18) {
            return true;
        }
        return false;
    }

    public static void main(String[] args) {
        System.out.println(isAdult(20));
        System.out.println(isAdult(15));
        if (isAdult(18)) {
            System.out.println("can vote");
        }
    }
}
```

Predice antes de ejecutar: ¿qué tres líneas salen?

Un método puede tener varios `return`. El primero que se ejecuta es el que cuenta.

## El molde, otra vez

Ahora puedes leer casi todo el molde: `public static void main(String[] args)` es un método llamado `main`, `static`, que no devuelve nada (`void`) y recibe un parámetro `args`. El tipo `String[]` es un arreglo, que verás en la unidad 7, y `public` se explica con las clases en la unidad 9.

## Errores típicos

Olvidar el `return` en algún camino:

```
Main.java:6: error: missing return statement
    }
    ^
```

Si el método promete un `int`, todos los caminos deben terminar en `return`. Aquí el `if` no cubría el caso contrario.

Llamar con los argumentos equivocados:

```
Main.java:6: error: method add in class Main cannot be applied to given types;
        System.out.println(add(3));
                           ^
  required: int,int
  found:    int
  reason: actual and formal argument lists differ in length
```

`required` dice lo que pide el método (dos `int`) y `found` lo que le diste (uno).

Olvidar `static`:

```
Main.java:6: error: non-static method greet() cannot be referenced from a static context
        greet();
        ^
```

Añade `static` delante del tipo del método.

Escribir un método dentro de `main`:

```
Main.java:3: error: illegal start of expression
        static int twice(int x) {
        ^
```

Los métodos van uno al lado del otro dentro de la clase, nunca uno dentro de otro.

## Palabras nuevas

- **Método**: bloque de código con nombre que se puede llamar.
- **Llamar**: ejecutar un método escribiendo su nombre y paréntesis.
- **Parámetro**: variable que recibe el método, declarada entre paréntesis.
- **Argumento**: valor que pasas al llamar al método.
- **return**: termina el método y entrega un resultado.
- **void**: el método no devuelve nada.
- **static**: por ahora, la palabra que llevan todos nuestros métodos; se explica en la unidad 9.
