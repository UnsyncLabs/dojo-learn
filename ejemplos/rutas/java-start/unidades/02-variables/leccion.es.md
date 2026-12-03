<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Variables y aritmética

Hasta ahora tu programa solo repetía textos fijos. Ahora vas a guardar datos y hacer cuentas con ellos.

## Qué es una variable

Una **variable** es una caja con nombre donde guardas un valor. En Java cada caja tiene un **tipo**, que dice qué clase de valor cabe dentro. Se crea así: tipo, nombre, `=`, valor y `;`.

```java run
public class Main {
    public static void main(String[] args) {
        int apples = 12;
        System.out.println(apples);
        apples = 20;
        System.out.println(apples);
    }
}
```

Predice antes de ejecutar: ¿qué dos números salen?

La primera línea **declara** la variable (la crea) y le da un valor. Más abajo, `apples = 20;` le pone un valor nuevo; el anterior se pierde. El tipo solo se escribe al crearla. Para imprimir el valor, escribe el nombre sin comillas.

## Los tipos básicos

- `int`: número entero, como `12`, `0` o `-7`.
- `double`: número con decimales, como `2.5`. Se escribe con punto, nunca con coma.
- `char`: un solo carácter entre comillas simples, como `'A'`.
- `boolean`: solo puede valer `true` (verdadero) o `false` (falso).
- `String`: un texto entre comillas dobles, como `"Ana"`. Va con S mayúscula.

```java run
public class Main {
    public static void main(String[] args) {
        int age = 19;
        double height = 1.75;
        char grade = 'B';
        boolean student = true;
        String name = "Ana";
        System.out.println(name + " " + age);
        System.out.println(height);
        System.out.println(grade);
        System.out.println(student);
    }
}
```

Predice antes de ejecutar: ¿qué imprime la primera línea? ¿Lleva espacio entre el nombre y la edad?

Con un `String`, el signo `+` **concatena**: une textos. Si uno de los lados es texto, el número se convierte en texto y se pega.

## Cuentas

Java usa `+`, `-`, `*` (multiplicar) y `/` (dividir). Igual que en matemáticas, `*` y `/` van antes que `+` y `-`. Los paréntesis cambian el orden.

```java run
public class Main {
    public static void main(String[] args) {
        int price = 3;
        int quantity = 4;
        int total = price * quantity + 2;
        System.out.println(total);
        System.out.println(price * (quantity + 2));
        System.out.println("Total: " + total);
        System.out.println("Sum: " + price + quantity);
    }
}
```

Predice antes de ejecutar: ¿por qué la última línea no muestra `7`?

En la última línea Java va de izquierda a derecha: primero une `"Sum: "` con `3`, y luego ese texto con `4`. Para sumar primero, usa paréntesis: `"Sum: " + (price + quantity)`.

## La división entera y el resto

Cuando divides dos `int`, el resultado es otro `int`: Java **corta** los decimales, no redondea. El operador `%` da el **resto** de la división.

```java run
public class Main {
    public static void main(String[] args) {
        int minutes = 135;
        System.out.println(minutes / 60);
        System.out.println(minutes % 60);
        System.out.println(7 / 2);
        System.out.println(7.0 / 2);
    }
}
```

Predice antes de ejecutar: ¿cuánto da `7 / 2`? ¿Y `7.0 / 2`?

`135 / 60` da `2` horas y `135 % 60` da `15` minutos sobrantes. Si al menos uno de los números es `double`, la división tiene decimales. Para pasar un `int` a `double` en una cuenta puedes escribir `(double) total / 3`. Eso se llama **conversión** (en inglés, *cast*).

## Cambiar una variable usando su valor

`x = x + 1` toma el valor actual de `x`, le suma 1 y lo guarda otra vez en `x`. Hay atajos: `x += 5` es `x = x + 5`, y `x++` suma 1.

```java run
public class Main {
    public static void main(String[] args) {
        int points = 10;
        points = points + 5;
        points += 3;
        points++;
        System.out.println(points);
    }
}
```

Predice antes de ejecutar: ¿con cuántos puntos acaba?

En los retos de esta unidad el código inicial ya lee la entrada por ti con `Scanner`. Tú solo calculas e imprimes. En la unidad 3 aprenderás a leerla tú.

## Errores típicos

Guardar un decimal en un `int`:

```
Main.java:3: error: incompatible types: possible lossy conversion from double to int
        int price = 2.5;
                    ^
```

"Lossy" significa que se perdería información (el `.5`). Usa `double` si el valor tiene decimales.

Guardar texto en un número:

```
Main.java:3: error: incompatible types: String cannot be converted to int
        int age = "18";
                  ^
```

`"18"` con comillas es texto. Quita las comillas.

Usar una variable sin darle valor:

```
Main.java:4: error: variable total might not have been initialized
```

Dale un valor inicial, por ejemplo `int total = 0;`.

Dividir un entero entre cero no es un error de compilación, sino de ejecución: `java.lang.ArithmeticException: / by zero`.

## Palabras nuevas

- **Variable**: caja con nombre que guarda un valor.
- **Tipo**: la clase de valor que cabe en la variable (`int`, `double`, `char`, `boolean`, `String`).
- **Declarar**: crear una variable escribiendo su tipo y su nombre.
- **Concatenar**: unir textos con `+`.
- **División entera**: dividir dos `int`; los decimales se cortan.
- **Resto (`%`)**: lo que sobra de una división entera.
- **Conversión (cast)**: cambiar un valor de tipo, como `(double) total`.
