<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Mapas

En un arreglo buscas por posición: "dame el valor del índice 2". Muchas veces quieres buscar por nombre: "dame la nota de Ana". Un **mapa** guarda parejas **clave** y **valor**. La clave es lo que usas para buscar, como en una agenda: el nombre es la clave y el teléfono es el valor.

## HashMap: put y get

```java run
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        HashMap<String, Integer> ages = new HashMap<>();
        ages.put("Ana", 20);
        ages.put("Leo", 31);
        System.out.println(ages.get("Leo"));
        ages.put("Ana", 21);
        System.out.println(ages.get("Ana"));
        System.out.println(ages.size());
    }
}
```

Predice antes de ejecutar: ¿qué edad sale para Ana?

- `HashMap<String, Integer>` dice el tipo de la clave y el del valor. Como en `ArrayList`, se escribe `Integer`, no `int`.
- `put(clave, valor)` guarda la pareja. Si la clave ya existía, **reemplaza** el valor viejo. Una clave no se repite nunca.
- `get(clave)` devuelve el valor de esa clave.
- `size()` dice cuántas claves hay.

## ¿Está o no está?

Si pides con `get` una clave que no existe, recibes `null`, que significa "nada". Hay dos formas de evitar sorpresas.

```java run
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        HashMap<String, String> phones = new HashMap<>();
        phones.put("Ana", "555-1234");
        System.out.println(phones.containsKey("Ana"));
        System.out.println(phones.containsKey("Bob"));
        System.out.println(phones.getOrDefault("Bob", "unknown"));
    }
}
```

Predice antes de ejecutar: ¿qué imprime la última línea?

- `containsKey(clave)` devuelve `true` o `false`. Úsalo en un `if` antes de `get`.
- `getOrDefault(clave, otro)` devuelve el valor si la clave existe y, si no, devuelve `otro`.

## Contar con un mapa

El uso más típico: contar cuántas veces aparece cada cosa. Para cada palabra, lee lo que llevaba (o 0 si es nueva) y guarda uno más.

```java run
import java.util.HashMap;

public class Main {
    public static void main(String[] args) {
        String[] words = {"red", "blue", "red", "green", "red"};
        HashMap<String, Integer> counts = new HashMap<>();
        for (String w : words) {
            counts.put(w, counts.getOrDefault(w, 0) + 1);
        }
        System.out.println(counts.get("red"));
        System.out.println(counts.get("blue"));
    }
}
```

Predice antes de ejecutar: ¿cuántos `red` cuenta?

## Recorrer un mapa y TreeMap

Con `keySet()` obtienes todas las claves, y con un for-each las recorres. Pero un `HashMap` **no guarda ningún orden**: las claves salen en el orden que a Java le resulte cómodo, que no es el de entrada ni el alfabético. Si necesitas la salida ordenada, usa un **TreeMap**: funciona igual, pero mantiene las claves ordenadas (alfabéticamente si son textos, de menor a mayor si son números).

```java run
import java.util.TreeMap;

public class Main {
    public static void main(String[] args) {
        String[] words = {"pear", "apple", "pear", "fig"};
        TreeMap<String, Integer> counts = new TreeMap<>();
        for (String w : words) {
            counts.put(w, counts.getOrDefault(w, 0) + 1);
        }
        for (String key : counts.keySet()) {
            System.out.println(key + " " + counts.get(key));
        }
    }
}
```

Predice antes de ejecutar: ¿qué palabra sale primero?

En los retos, cuando la salida tenga que salir ordenada, usa `TreeMap`. Así el resultado es siempre el mismo. Cuidado: el orden alfabético de Java pone las mayúsculas antes que las minúsculas (`Zoe` va antes que `ana`).

## Errores típicos

Usar el valor de una clave que no existe:

```
Exception in thread "main" java.lang.NullPointerException: Cannot invoke "java.lang.Integer.intValue()" because the return value of "java.util.HashMap.get(Object)" is null
	at Main.main(Main.java:7)
```

Se lee al final: `get` devolvió `null` porque la clave no estaba, y `null` no se puede guardar en un `int`. Comprueba antes con `containsKey` o usa `getOrDefault`.

Olvidar el `import`:

```
Main.java:3: error: cannot find symbol
        HashMap<String, Integer> ages = new HashMap<>();
        ^
  symbol:   class HashMap
  location: class Main
```

Añade `import java.util.HashMap;` (o `java.util.TreeMap`) al principio del archivo.

Guardar un valor del tipo equivocado:

```
Main.java:6: error: incompatible types: String cannot be converted to Integer
        ages.put("Ana", "20");
                        ^
```

El mapa espera un `Integer` y le diste el texto `"20"`. Quita las comillas o convierte con `Integer.parseInt`.

## Palabras nuevas

- **Mapa**: colección de parejas clave y valor.
- **Clave**: lo que usas para buscar; no se repite.
- **Valor**: el dato guardado con cada clave.
- **put / get**: guardar y leer por clave.
- **containsKey**: dice si una clave existe.
- **getOrDefault**: lee el valor o, si no existe, uno por defecto.
- **null**: "nada"; lo devuelve `get` si la clave no está.
- **TreeMap**: mapa que mantiene las claves ordenadas.
