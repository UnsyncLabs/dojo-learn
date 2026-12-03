<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Arreglos y listas

Hasta ahora cada variable guardaba un solo valor. Si tienes las notas de 30 alumnos, no quieres 30 variables. Un **arreglo** guarda muchos valores del mismo tipo bajo un solo nombre, uno detrás de otro.

## Tu primer arreglo

Se escribe el tipo seguido de `[]`. Los valores van entre llaves, separados por comas.

```java run
public class Main {
    public static void main(String[] args) {
        int[] grades = {70, 85, 92};
        System.out.println(grades[0]);
        System.out.println(grades[2]);
        System.out.println(grades.length);
    }
}
```

Predice antes de ejecutar: ¿qué tres números salen?

- Cada valor ocupa una posición numerada llamada **índice**. El primer índice es `0`, no `1`.
- `grades[2]` lee el valor del índice 2, que es el tercero.
- `grades.length` es el **tamaño**: cuántos valores caben. Va sin paréntesis.
- El último índice siempre es `length - 1`.

## Crear un arreglo vacío y llenarlo

Si no conoces los valores al escribir el programa, crea el arreglo con `new` y su tamaño. Java lo llena de ceros. Luego cambias cada casilla con `=`.

```java run
public class Main {
    public static void main(String[] args) {
        int[] squares = new int[4];
        for (int i = 0; i < squares.length; i++) {
            squares[i] = i * i;
        }
        for (int i = 0; i < squares.length; i++) {
            System.out.println(i + " -> " + squares[i]);
        }
    }
}
```

Predice antes de ejecutar: ¿qué valor tiene `squares[3]`?

El bucle `for` con `i` desde `0` hasta `i < length` es la forma típica de **recorrer** un arreglo: visitar cada casilla una vez. Con `Scanner` puedes leer primero cuántos datos vienen, crear `new int[n]` y llenarlo en un bucle.

## for-each: recorrer sin índice

Cuando solo quieres leer cada valor y el índice no te importa, hay un `for` más corto, el **for-each**. Se lee "para cada `g` en `grades`".

```java run
public class Main {
    public static void main(String[] args) {
        int[] grades = {70, 85, 92};
        int sum = 0;
        for (int g : grades) {
            sum = sum + g;
        }
        System.out.println(sum);
    }
}
```

Predice antes de ejecutar: ¿cuánto vale `sum` al final?

En cada vuelta, `g` toma el siguiente valor del arreglo. No sirve para cambiar casillas: para eso usa el `for` con índice.

## ArrayList: una lista que crece

Un arreglo tiene un tamaño fijo desde que lo creas. Si no sabes cuántos valores llegarán, usa un **ArrayList**: una lista que crece cada vez que añades algo. Hay que importarla, igual que `Scanner`.

```java run
import java.util.ArrayList;

public class Main {
    public static void main(String[] args) {
        ArrayList<String> names = new ArrayList<>();
        names.add("Ana");
        names.add("Leo");
        names.add("Mia");
        System.out.println(names.size());
        System.out.println(names.get(1));
        for (String n : names) {
            System.out.println(n);
        }
    }
}
```

Predice antes de ejecutar: ¿qué nombre sale en la segunda línea?

- `ArrayList<String>` dice qué tipo guarda la lista, entre `< >`.
- `add(x)` añade al final. `get(i)` lee el índice `i`. `size()` dice cuántos hay, con paréntesis.
- `set(i, x)` cambia el valor del índice `i`, y `contains(x)` dice si `x` está en la lista.

Para guardar números no se escribe `int` entre `< >`, sino `Integer`: `ArrayList<Integer>`. `Integer` es la versión "objeto" de `int`; Java convierte entre los dos solo. Lo de objeto lo entenderás en la unidad 9.

## El molde, otra vez

Ya puedes leer `String[] args` en `main`: es un arreglo de textos. Sirve para recibir datos al arrancar el programa desde una terminal. En Dojo siempre llega vacío y no lo usaremos.

## Errores típicos

Leer un índice que no existe:

```
Exception in thread "main" java.lang.ArrayIndexOutOfBoundsException: Index 3 out of bounds for length 3
	at Main.main(Main.java:4)
```

El arreglo tiene 3 valores, así que sus índices son 0, 1 y 2. El 3 está fuera. Suele pasar con `i <= length` en lugar de `i < length`. Con `ArrayList` el mensaje es parecido: `IndexOutOfBoundsException`.

Poner un tipo básico en `< >`:

```
Main.java:5: error: unexpected type
        ArrayList<int> nums = new ArrayList<>();
                  ^
  required: reference
  found:    int
```

`ArrayList` solo guarda objetos (`reference`). Cambia `int` por `Integer`.

Usar paréntesis con `length` en un arreglo:

```
Main.java:4: error: cannot find symbol
        System.out.println(nums.length());
                               ^
  symbol:   method length()
  location: variable nums of type int[]
```

En un arreglo es `length` sin paréntesis. En un `ArrayList` es `size()`, y en un `String` es `length()` con paréntesis. Sí, son tres formas distintas.

## Palabras nuevas

- **Arreglo**: varios valores del mismo tipo con un solo nombre y tamaño fijo.
- **Índice**: posición de un valor; empieza en 0.
- **length**: tamaño de un arreglo, sin paréntesis.
- **Recorrer**: visitar cada valor una vez con un bucle.
- **for-each**: `for (tipo x : coleccion)`, recorre sin índice.
- **ArrayList**: lista que crece con `add`, se lee con `get` y se mide con `size()`.
- **Integer**: la forma de escribir `int` dentro de `< >`.
