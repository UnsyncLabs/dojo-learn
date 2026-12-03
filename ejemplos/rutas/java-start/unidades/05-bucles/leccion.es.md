<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Bucles

Imagina que tienes que imprimir los números del 1 al 100. Escribir cien `println` no tiene sentido. Un **bucle** repite un bloque de código tantas veces como haga falta.

## while: repetir mientras se cumpla algo

`while` funciona como un `if` que se repite: mientras la condición sea `true`, ejecuta el bloque y vuelve a preguntar.

```java run
public class Main {
    public static void main(String[] args) {
        int count = 1;
        while (count <= 3) {
            System.out.println(count);
            count++;
        }
        System.out.println("end");
    }
}
```

Predice antes de ejecutar: ¿qué números salen? ¿Cuánto vale `count` cuando el bucle termina?

Cada repetición se llama **vuelta** (o iteración). Algo dentro del bucle tiene que cambiar la condición; aquí es `count++`. Si nada la cambia, el bucle no termina nunca: es un **bucle infinito**.

## for: contar de un número a otro

Cuando sabes cuántas vueltas quieres, `for` es más cómodo. Junta en una línea las tres partes del contador: el valor inicial, la condición y el paso.

```java run
public class Main {
    public static void main(String[] args) {
        for (int i = 1; i <= 5; i++) {
            System.out.print(i + " ");
        }
        System.out.println();
        for (int i = 10; i > 0; i -= 3) {
            System.out.println(i);
        }
    }
}
```

Predice antes de ejecutar: ¿qué números salen en el segundo bucle?

Lee `for (int i = 1; i <= 5; i++)` así: "empieza con `i` en 1; mientras `i` sea como mucho 5, ejecuta el bloque; después de cada vuelta, suma 1 a `i`".

## Acumular y contar

Un **acumulador** es una variable que va sumando algo en cada vuelta. Se crea **antes** del bucle, con valor 0. Un **contador** es parecido, pero suma 1 cada vez que pasa algo.

```java run
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner in = new Scanner(System.in);
        int n = in.nextInt();
        int total = 0;
        int negatives = 0;
        for (int i = 0; i < n; i++) {
            int value = in.nextInt();
            total += value;
            if (value < 0) {
                negatives++;
            }
        }
        System.out.println(total);
        System.out.println(negatives);
    }
}
```

Este ejemplo necesita entrada: escribe `4` en la primera línea y luego `5`, `-2`, `10`, `-1`, uno por línea.

Predice antes de ejecutar: ¿qué dos números salen? ¿Y si la primera línea es `0`?

Fíjate en el patrón: primero se lee cuántos datos hay, y después un `for` lee exactamente esa cantidad.

## break: salir antes de tiempo

`break` termina el bucle en ese mismo momento, aunque la condición siga siendo verdadera.

```java run
public class Main {
    public static void main(String[] args) {
        for (int i = 1; i <= 100; i++) {
            if (i * i > 30) {
                System.out.println(i);
                break;
            }
        }
    }
}
```

Predice antes de ejecutar: ¿cuál es el primer número cuyo cuadrado pasa de 30?

## do while: al menos una vuelta

`do { ... } while (condición);` ejecuta el bloque primero y pregunta después. Por eso siempre hace al menos una vuelta. Es útil, por ejemplo, para contar las cifras de un número, porque el 0 también tiene una cifra.

```java run
public class Main {
    public static void main(String[] args) {
        int number = 0;
        int digits = 0;
        do {
            digits++;
            number = number / 10;
        } while (number > 0);
        System.out.println(digits);
    }
}
```

Predice antes de ejecutar: ¿qué sale con `0`? ¿Y si cambias `number` a `4096`? ¿Qué pasaría con un `while` normal y el 0?

## Errores típicos

La variable del `for` solo existe dentro del bucle:

```
Main.java:6: error: cannot find symbol
        System.out.println(i);
                           ^
  symbol:   variable i
  location: class Main
```

Si necesitas el valor después, crea la variable antes del bucle.

Contar una vuelta de más o de menos: `i < 5` y `i <= 5` no son lo mismo. Antes de ejecutar, comprueba a mano la primera y la última vuelta.

Crear el acumulador dentro del bucle: `int total = 0;` dentro del bloque vuelve a 0 en cada vuelta. Créalo fuera.

Bucle infinito: no sale ningún mensaje de error, pero el programa no termina y Dojo lo corta por tiempo. Revisa que algo dentro del bucle acerque la condición a `false`.

## Palabras nuevas

- **Bucle**: bloque que se repite.
- **Vuelta (iteración)**: cada repetición del bucle.
- **while**: repite mientras la condición sea verdadera.
- **for**: bucle con inicio, condición y paso en una línea.
- **do while**: como `while`, pero hace al menos una vuelta.
- **Acumulador**: variable que va sumando valores.
- **Contador**: variable que suma 1 cada vez que pasa algo.
- **break**: sale del bucle en ese momento.
- **Bucle infinito**: bucle cuya condición nunca llega a ser falsa.
