<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Variables y aritmética

Hasta ahora tus programas escribían textos fijos. Ahora vas a guardar valores, cambiarlos y calcular con ellos.

## Una variable es una caja con nombre y tipo

Una **variable** es una caja con nombre donde guardas un valor. En C++ cada caja tiene un **tipo**: la clase de valor que admite. La creas escribiendo el tipo, el nombre y, normalmente, un valor inicial. A esto se le llama **declarar** la variable.

```cpp run
#include <iostream>

int main() {
    int apples = 5;
    std::cout << apples << '\n';
    std::cout << apples + 2 << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué dos números salen?

`int apples = 5;` crea una caja `apples` de tipo `int` con un 5 dentro. Al escribir `apples` sin comillas, C++ usa lo que hay en la caja.

## Los cinco tipos básicos

| Tipo | Guarda | Ejemplo |
|---|---|---|
| `int` | números enteros | `int age = 19;` |
| `double` | números con decimales | `double price = 2.5;` |
| `char` | un solo carácter, entre comillas simples | `char grade = 'A';` |
| `bool` | verdadero o falso | `bool open = true;` |
| `std::string` | texto, entre comillas dobles | `std::string name = "Ada";` |

`std::string` necesita una línea más en el molde: `#include <string>`.

```cpp run
#include <iostream>
#include <string>

int main() {
    int age = 19;
    double price = 2.5;
    char grade = 'A';
    bool open = true;
    std::string name = "Ada";
    std::cout << name << " " << age << " " << grade << '\n';
    std::cout << price << " " << open << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cómo se imprime `true`?

Un `bool` sale como `1` (verdadero) o `0` (falso). Así lo escribe `std::cout`.

## Asignar: cambiar lo que hay en la caja

El signo `=` no significa "es igual". Significa "guarda en la caja de la izquierda el valor de la derecha". A esto se le llama **asignación**. La caja ya existe, así que no repites el tipo.

```cpp run
#include <iostream>

int main() {
    int points = 10;
    points = 25;
    points = points + 5;
    std::cout << points << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿sale 10, 25 o 30?

`points = points + 5;` se lee de derecha a izquierda: primero calcula `points + 5` con el valor actual, luego guarda el resultado en `points`.

## Aritmética

Los operadores son `+` (sumar), `-` (restar), `*` (multiplicar) y `/` (dividir). Como en matemáticas, `*` y `/` van antes que `+` y `-`. Los paréntesis cambian el orden.

```cpp run
#include <iostream>

int main() {
    std::cout << 2 + 3 * 4 << '\n';
    std::cout << (2 + 3) * 4 << '\n';
    std::cout << 7.0 / 2 << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuánto vale cada línea?

## División entera y resto

Aquí está la trampa más famosa. Si divides dos `int`, el resultado también es `int`: C++ quita los decimales. Esto se llama **división entera**. Para quedarte con lo que sobra, usa `%`, el **resto** de la división.

```cpp run
#include <iostream>

int main() {
    int minutes = 135;
    std::cout << minutes / 60 << '\n';
    std::cout << minutes % 60 << '\n';
    std::cout << 7 / 2 << " " << 7.0 / 2 << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuántas horas y minutos son 135 minutos? ¿Qué diferencia hay entre `7 / 2` y `7.0 / 2`?

`135 / 60` da `2` (horas completas) y `135 % 60` da `15` (minutos que sobran). Si al menos uno de los dos números es `double`, la división conserva los decimales: `7.0 / 2` da `3.5`. El `%` solo funciona con enteros.

## Errores típicos

Usar una variable que no has declarado, o con el nombre mal escrito:

```text
main.cpp:6:18: error: 'total' was not declared in this scope
```

C++ no conoce ese nombre. Revisa que lo declaraste antes con su tipo y que lo escribes igual: `Total` y `total` son nombres distintos.

Guardar un texto en una caja de números:

```text
main.cpp:5:15: error: invalid conversion from 'const char*' to 'int' [-fpermissive]
    5 |     int age = "twenty";
```

"Conversión no válida": intentas meter un texto en un `int`. Guarda el número sin comillas (`int age = 20;`) o usa `std::string`.

Un error sin mensaje: `int half = 7 / 2;` guarda `3`, no `3.5`. Si necesitas decimales, usa `double` y escribe al menos un número con punto: `7.0 / 2`.

## Palabras nuevas

- **Variable**: caja con nombre que guarda un valor. Ejemplo: `apples`.
- **Tipo**: clase de valor que admite la caja. Ejemplo: `int`.
- **Declarar**: crear una variable con su tipo. Ejemplo: `int apples = 5;`.
- **Asignación**: guardar un valor nuevo con `=`. Ejemplo: `points = 25;`.
- **`double`**: número con decimales. Ejemplo: `2.5`.
- **`char`**: un carácter entre comillas simples. Ejemplo: `'A'`.
- **`bool`**: `true` o `false`; se imprime como `1` o `0`.
- **`std::string`**: texto; necesita `#include <string>`.
- **División entera**: `/` entre dos `int`, sin decimales. Ejemplo: `7 / 2` es `3`.
- **Resto**: lo que sobra de una división entera, con `%`. Ejemplo: `7 % 2` es `1`.
