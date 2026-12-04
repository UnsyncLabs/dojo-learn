<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Trabajar con String

Un `String` es un texto. Por dentro funciona casi como un arreglo de `char`: cada letra tiene un índice que empieza en 0. La diferencia es que se maneja con **métodos**, que se llaman con un punto: `texto.metodo()`.

## length y charAt: medir y leer una letra

```java run
public class Main {
    public static void main(String[] args) {
        String word = "Java";
        System.out.println(word.length());
        System.out.println(word.charAt(0));
        System.out.println(word.charAt(word.length() - 1));
    }
}
```

Predice antes de ejecutar: ¿qué tres líneas salen?

- `length()` dice cuántos caracteres tiene. En un `String` lleva paréntesis.
- `charAt(i)` devuelve el carácter del índice `i`, como un `char`.
- El último carácter está en `length() - 1`, igual que en los arreglos.

## Recorrer un texto letra a letra

Con un `for` y `charAt` visitas cada carácter. Así puedes contar o buscar.

```java run
public class Main {
    public static void main(String[] args) {
        String text = "banana";
        int count = 0;
        for (int i = 0; i < text.length(); i++) {
            if (text.charAt(i) == 'a') {
                count++;
            }
        }
        System.out.println(count);
    }
}
```

Predice antes de ejecutar: ¿cuántas `a` cuenta?

Fíjate en las comillas: `'a'` con comillas simples es un `char`, una sola letra. `"a"` con comillas dobles es un `String`. Un `char` sí se compara con `==`.

## substring: recortar

`substring(desde, hasta)` devuelve un trozo nuevo. Incluye el índice `desde` y **no** incluye `hasta`. Con un solo número, corta desde ahí hasta el final.

```java run
public class Main {
    public static void main(String[] args) {
        String date = "2026-12-03";
        System.out.println(date.substring(0, 4));
        System.out.println(date.substring(5, 7));
        System.out.println(date.substring(8));
    }
}
```

Predice antes de ejecutar: ¿qué imprime cada línea?

Un truco para no equivocarte: `hasta - desde` es la cantidad de caracteres que obtienes. `substring(0, 4)` da 4 caracteres.

## indexOf: buscar

`indexOf(x)` dice en qué índice aparece `x` por primera vez. Si no aparece, devuelve `-1`. Sirve con un `char` o con un `String`.

```java run
public class Main {
    public static void main(String[] args) {
        String email = "ana@mail.com";
        int at = email.indexOf('@');
        System.out.println(at);
        System.out.println(email.substring(0, at));
        System.out.println(email.indexOf("xyz"));
    }
}
```

Predice antes de ejecutar: ¿qué número sale en la primera línea?

`indexOf` y `substring` juntos sirven para partir un texto en trozos. Comprueba siempre el `-1` antes de recortar.

## equals frente a ==

Para saber si dos textos son iguales, usa `equals`. **No** uses `==` con `String`.

```java run
public class Main {
    public static void main(String[] args) {
        String a = "hello";
        String b = "hel";
        b = b + "lo";
        System.out.println(a == b);
        System.out.println(a.equals(b));
        System.out.println("YES".equalsIgnoreCase("yes"));
    }
}
```

Predice antes de ejecutar: ¿salen dos `true`?

`==` pregunta si las dos variables apuntan **al mismo objeto** en memoria (un objeto es un valor guardado en memoria; lo verás en la unidad 9), no si tienen las mismas letras. `b` se construyó mientras el programa corría, así que es otro objeto aunque diga lo mismo, y `==` da `false`. A veces `==` parece funcionar por casualidad, y por eso este error engaña tanto. `equals` compara letra a letra. `equalsIgnoreCase` hace lo mismo sin distinguir mayúsculas de minúsculas.

Otros métodos útiles: `toUpperCase()` y `toLowerCase()` devuelven el texto en mayúsculas o minúsculas, y `trim()` quita espacios del principio y del final. Ninguno cambia el texto original: todos devuelven uno nuevo. Por eso se escribe `s = s.trim();`.

## Errores típicos

Leer más allá del final:

```
Exception in thread "main" java.lang.StringIndexOutOfBoundsException: Index 3 out of bounds for length 3
	at Main.main(Main.java:4)
```

El texto tiene 3 caracteres (índices 0, 1 y 2) y pediste el 3. Con `substring` el mensaje dice `Range [1, 5) out of bounds for length 3`: el corte se sale del texto.

Comparar un `char` con un `String`:

```
Main.java:4: error: bad operand types for binary operator '=='
        if (word.charAt(0) == "c") {
                           ^
  first type:  char
  second type: String
```

`charAt` devuelve un `char`. Usa comillas simples: `'c'`.

Olvidar los paréntesis de `length()`:

```
Main.java:4: error: cannot find symbol
        System.out.println(word.length);
                               ^
  symbol:   variable length
  location: variable word of type String
```

En un `String`, `length` es un método y necesita `()`.

## Palabras nuevas

- **charAt(i)**: devuelve el carácter del índice `i`.
- **substring(a, b)**: trozo desde `a` hasta antes de `b`.
- **indexOf(x)**: primer índice donde está `x`, o `-1` si no está.
- **equals**: compara dos textos letra a letra.
- **equalsIgnoreCase**: como `equals`, sin mirar mayúsculas.
- **==**: con textos, compara si son el mismo objeto; no lo uses para comparar `String`.
- **trim**: quita espacios al principio y al final.
