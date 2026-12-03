<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Excepciones

Ya has visto programas que se caen mientras corren: `ArithmeticException` al dividir entre cero, `ArrayIndexOutOfBoundsException` con un índice de más. Cada uno de esos avisos es una **excepción**: un objeto que Java **lanza** cuando algo sale mal y que, si nadie lo atrapa, detiene el programa. En esta unidad aprendes a atraparlas para que el programa siga.

## Integer.parseInt: de texto a número

Muchas veces la entrada llega como texto y necesitas un número. `Integer.parseInt(texto)` convierte un `String` en `int`. Si el texto no es un número entero, lanza una `NumberFormatException`.

```java run
public class Main {
    public static void main(String[] args) {
        int a = Integer.parseInt("42");
        System.out.println(a + 1);
        int b = Integer.parseInt("12a");
        System.out.println(b);
        System.out.println("end");
    }
}
```

Predice antes de ejecutar: ¿llega a imprimirse `end`?

El programa imprime primero `43`. La línea con `"12a"` lanza una excepción antes de llegar a `end`. Java se detiene y muestra el error. Para `double` tienes `Double.parseDouble`, que funciona igual.

## try y catch: atrapar la excepción

Pon el código que puede fallar dentro de `try`. Justo después, un `catch` dice qué excepción atrapas y qué hacer si llega.

```java run
public class Main {
    public static void main(String[] args) {
        String[] inputs = {"10", "abc", "-3", "4.5"};
        for (String s : inputs) {
            try {
                int n = Integer.parseInt(s);
                System.out.println(n * 2);
            } catch (NumberFormatException e) {
                System.out.println(s + " is not a whole number");
            }
        }
        System.out.println("end");
    }
}
```

Predice antes de ejecutar: ¿cuántas líneas dicen `is not a whole number`?

- Si dentro de `try` todo va bien, el `catch` se salta.
- Si una línea del `try` lanza la excepción, el resto del `try` se salta y se ejecuta el `catch`. Luego el programa **sigue** después del bloque.
- `e` es la excepción atrapada. `e.getMessage()` te da su mensaje.

## Validar la entrada

Con `try` y `catch` puedes comprobar lo que escribe el usuario en lugar de dejar que el programa se caiga. Lee la línea entera como texto con `nextLine()` y conviértela tú. Si tu programa lee de verdad, el patrón es este:

```java
String line = in.nextLine().trim();
try {
    int age = Integer.parseInt(line);
    System.out.println("ok " + age);
} catch (NumberFormatException e) {
    System.out.println("not a number");
}
```

`trim()` quita los espacios de los lados, porque `parseInt(" 5")` también falla. Además de comprobar que es un número, a veces hay que comprobar que tenga sentido: una edad de -4 es un número, pero no es válida. Eso lo decides tú con un `if`.

## throw: lanzar tu propia excepción

Un método también puede lanzar una excepción para avisar de que le dieron un dato que no sirve. Se escribe `throw new` y el tipo de excepción, con un mensaje. `IllegalArgumentException` es la que se usa para "argumento no válido".

```java run
public class Main {
    static int checkAge(int age) {
        if (age < 0 || age > 130) {
            throw new IllegalArgumentException("out of range");
        }
        return age;
    }

    public static void main(String[] args) {
        int[] ages = {20, -4, 130};
        for (int a : ages) {
            try {
                System.out.println("ok " + checkAge(a));
            } catch (IllegalArgumentException e) {
                System.out.println("error: " + e.getMessage());
            }
        }
    }
}
```

Predice antes de ejecutar: ¿qué edad produce la línea de error?

`throw` termina el método en el acto, como `return`, pero en lugar de devolver un valor lanza la excepción a quien lo llamó. Ese `catch` la recibe con el mensaje que escribiste.

## Errores típicos

La excepción que nadie atrapa:

```
Exception in thread "main" java.lang.NumberFormatException: For input string: "12a"
	at Main.main(Main.java:5)
```

`For input string: "12a"` te dice el texto exacto que no se pudo convertir. Es la línea 5 del primer ejemplo de esta lección. Busca la línea `Main.java:5` y rodea esa conversión con `try` y `catch`.

Usar fuera del `try` una variable creada dentro:

```
Main.java:8: error: cannot find symbol
        System.out.println(n);
                           ^
  symbol:   variable n
  location: class Main
```

Una variable declarada entre las llaves del `try` solo existe ahí dentro. Úsala dentro del `try`, o declárala antes del `try` con un valor inicial: `int n = 0;`.

Atrapar la excepción equivocada: si escribes `catch (ArithmeticException e)` alrededor de un `parseInt`, ese `catch` no atrapa la `NumberFormatException` y el programa se cae igual. El tipo del `catch` debe coincidir con el de la excepción que se lanza.

## Palabras nuevas

- **Excepción**: objeto que Java lanza cuando algo falla mientras el programa corre.
- **Lanzar**: producir una excepción; con `throw` lo haces tú.
- **try**: bloque con el código que puede fallar.
- **catch**: bloque que atrapa un tipo de excepción y decide qué hacer.
- **Integer.parseInt**: convierte un texto en `int`.
- **NumberFormatException**: la lanza `parseInt` si el texto no es un entero.
- **IllegalArgumentException**: excepción para avisar de un dato no válido.
- **getMessage()**: devuelve el mensaje de una excepción.
