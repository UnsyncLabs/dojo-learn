<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Decisiones

Hasta ahora tu programa ejecutaba todas las líneas, una detrás de otra. Ahora va a elegir: si pasa algo, hace una cosa; si no, hace otra.

## Comparar valores

Una **comparación** pregunta algo sobre dos valores y responde `true` o `false`. El resultado es un `boolean`.

- `==` igual, `!=` distinto
- `<` menor, `>` mayor
- `<=` menor o igual, `>=` mayor o igual

```java run
public class Main {
    public static void main(String[] args) {
        int age = 17;
        System.out.println(age >= 18);
        System.out.println(age == 17);
        System.out.println(age != 17);
    }
}
```

Predice antes de ejecutar: ¿qué tres valores salen?

Ojo: `=` guarda un valor y `==` compara. Son cosas distintas.

## if: hacer algo solo a veces

`if` ejecuta un bloque solo si la condición entre paréntesis es `true`. El bloque va entre llaves.

```java run
public class Main {
    public static void main(String[] args) {
        int temperature = 31;
        if (temperature > 30) {
            System.out.println("hot");
        }
        System.out.println("done");
    }
}
```

Predice antes de ejecutar: ¿qué sale si cambias `31` por `30`?

La línea `done` está fuera de las llaves, así que se ejecuta siempre.

## else: el otro camino

`else` va justo después del bloque del `if` y se ejecuta cuando la condición es `false`. Siempre se ejecuta uno de los dos bloques, nunca los dos.

```java run
public class Main {
    public static void main(String[] args) {
        int number = 7;
        if (number % 2 == 0) {
            System.out.println("even");
        } else {
            System.out.println("odd");
        }
    }
}
```

Predice antes de ejecutar: ¿qué sale con `7`? ¿Y con `0`?

`number % 2` es el resto de dividir entre 2. Si es 0, el número es par. Cuidado con los negativos: en Java `-3 % 2` da `-1`, no `1`. Por eso es más seguro preguntar `== 0` que `== 1`.

## else if: varias opciones

Con `else if` encadenas preguntas. Java las revisa **de arriba abajo** y entra en la **primera** que sea verdadera. Las demás se saltan.

```java run
public class Main {
    public static void main(String[] args) {
        int score = 85;
        if (score >= 90) {
            System.out.println("A");
        } else if (score >= 80) {
            System.out.println("B");
        } else if (score >= 70) {
            System.out.println("C");
        } else {
            System.out.println("F");
        }
    }
}
```

Predice antes de ejecutar: ¿qué letra sale con `85`? ¿Y si pones la pregunta `score >= 70` la primera?

El orden importa: si preguntas primero `score >= 70`, un 95 entra ahí y nunca llega a la `A`.

## Juntar condiciones: &&, || y !

- `a && b` (y): verdadero si **las dos** son verdaderas.
- `a || b` (o): verdadero si **al menos una** es verdadera.
- `!a` (no): da la vuelta al valor.

```java run
public class Main {
    public static void main(String[] args) {
        int hour = 22;
        boolean weekend = false;
        if (hour >= 9 && hour < 18) {
            System.out.println("open");
        } else {
            System.out.println("closed");
        }
        if (weekend || hour >= 20) {
            System.out.println("relax");
        }
        System.out.println(!weekend);
    }
}
```

Predice antes de ejecutar: ¿qué tres líneas salen?

Para comprobar si un número está en un rango, como entre 9 y 18, necesitas dos comparaciones unidas con `&&`. En Java no se puede escribir `9 <= hour < 18`.

Para comparar textos (`String`) no uses `==`; usa `name.equals("Ana")`. Lo verás a fondo en la unidad 8.

## Errores típicos

Usar `=` en lugar de `==`:

```
Main.java:4: error: incompatible types: int cannot be converted to boolean
        if (x = 5) {
              ^
```

`x = 5` guarda un 5, no compara. El `if` necesita un `boolean`. Escribe `x == 5`.

Poner `;` después del `if`:

```
Main.java:8: error: 'else' without 'if'
        else {
        ^
```

Con `if (x > 3);` el punto y coma cierra el `if` ahí mismo, vacío. El bloque siguiente queda suelto y el `else` ya no tiene `if`. Quita ese `;`. Si no hay `else`, no sale ningún error, pero el bloque se ejecuta siempre: es un fallo silencioso.

Olvidar las llaves: sin `{ }`, el `if` solo controla la primera línea que le sigue. Pon siempre llaves, aunque haya una sola línea.

## Palabras nuevas

- **Condición**: una expresión que vale `true` o `false`, como `age >= 18`.
- **Comparación**: operadores `==`, `!=`, `<`, `>`, `<=`, `>=`.
- **if / else**: ejecutan un bloque u otro según la condición.
- **else if**: añade otra pregunta cuando las anteriores fueron falsas.
- **Bloque**: las líneas entre `{` y `}`.
- **&& / || / !**: "y", "o" y "no" para combinar condiciones.
