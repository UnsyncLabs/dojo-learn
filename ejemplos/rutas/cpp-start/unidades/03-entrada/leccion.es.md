<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Leer datos

Un programa que siempre escribe lo mismo sirve de poco. En esta unidad lees datos de la **entrada estándar**: el texto que llega al programa desde fuera. En Dojo, ese texto es lo que escribes en la caja de entrada, una línea por renglón.

Todos los ejemplos de esta unidad **necesitan entrada**. Antes de pulsar ▶ Run, escribe en la caja lo que indica cada ejemplo.

## std::cin y >>

`std::cin` es la entrada, igual que `std::cout` es la salida. El operador `>>` saca un valor de la entrada y lo guarda en una variable. Fíjate en la dirección de las flechas: los datos van de `std::cin` hacia la variable.

```cpp run
#include <iostream>

int main() {
    int a;
    int b;
    std::cin >> a >> b;
    std::cout << a + b << '\n';
    return 0;
}
```

Entrada para probar: `3` en una línea y `4` en la siguiente.

Predice antes de ejecutar: ¿qué sale? ¿Y si escribes `3 4` en una sola línea?

`>>` salta espacios y saltos de línea, y lee hasta el siguiente espacio. Por eso da igual si los números van en la misma línea o en líneas distintas. `>>` también lee en el tipo de la variable: en un `int` lee un entero, en un `double` un número con decimales, en un `std::string` una palabra.

## std::getline: una línea entera

Con `>>`, un `std::string` recibe solo una palabra. Si el texto tiene espacios, como un nombre completo, usa `std::getline(std::cin, variable)`. Lee la línea entera, espacios incluidos, hasta el salto de línea.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string word;
    std::string line;
    std::cin >> word;
    std::getline(std::cin >> std::ws, line);
    std::cout << "[" << word << "]" << '\n';
    std::cout << "[" << line << "]" << '\n';
    return 0;
}
```

Entrada para probar: `hello` en la primera línea y `Ada Lovelace` en la segunda.

Predice antes de ejecutar: ¿qué queda dentro de cada par de corchetes?

¿Qué hace `std::cin >> std::ws`? Después de `std::cin >> word`, el salto de línea que había detrás de `hello` sigue en la entrada. Si llamas a `std::getline` justo después, lee ese resto vacío y devuelve una línea vacía. `std::ws` se salta los espacios y saltos pendientes antes de leer. Regla práctica: si mezclas `>>` y `std::getline`, escribe `std::getline(std::cin >> std::ws, line)`.

## De texto a número: std::stoi y std::stod

A veces tienes un número guardado como texto, por ejemplo porque leíste la línea entera. Para convertirlo:

- `std::stoi(text)` convierte texto en `int` ("string to int").
- `std::stod(text)` convierte texto en `double` ("string to double").
- `std::to_string(number)` hace lo contrario: número a texto.

Las tres necesitan `#include <string>`.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string text;
    std::getline(std::cin, text);
    int number = std::stoi(text);
    std::cout << number * 2 << '\n';
    std::cout << text + text << '\n';
    return 0;
}
```

Entrada para probar: `21`.

Predice antes de ejecutar: ¿qué hace `*` con el número? ¿Y `+` con el texto?

Con números, `+` suma. Con `std::string`, `+` **concatena**: pega un texto detrás de otro. Por eso `"21" + "21"` da `2121`.

## Entre int y double

Guardar un `double` en un `int` quita los decimales sin redondear. Para hacerlo a propósito y que se vea, usa `static_cast<int>(value)`. Al revés, `static_cast<double>(value)` convierte un entero en decimal antes de dividir.

```cpp run
#include <iostream>

int main() {
    double price = 9.99;
    int whole = static_cast<int>(price);
    int total = 7;
    int people = 2;
    std::cout << whole << '\n';
    std::cout << static_cast<double>(total) / people << '\n';
    return 0;
}
```

Este ejemplo no necesita entrada.

Predice antes de ejecutar: ¿`whole` vale 9 o 10?

## Errores típicos

Convertir con `std::stoi` un texto que no es un número, por ejemplo `abc`. Compila bien, pero al ejecutar se para con:

```text
terminate called after throwing an instance of 'std::invalid_argument'
  what():  stoi
```

Significa: "`stoi` recibió algo que no es un número". Revisa qué línea estás convirtiendo y que la entrada tenga el formato esperado.

Leer un texto en un `int` con `>>`: si la entrada es `abc` y haces `std::cin >> number;`, no sale ningún mensaje. La lectura falla en silencio y `number` queda en `0`. Si tu programa da `0` sin motivo, comprueba el orden y el tipo de lo que lees.

Olvidar `std::ws` al mezclar `>>` con `std::getline`: tampoco hay mensaje, pero la línea leída sale vacía.

## Palabras nuevas

- **Entrada estándar**: el texto que recibe el programa. En Dojo, la caja de entrada.
- **`std::cin`**: la entrada; con `>>` lees un valor. Ejemplo: `std::cin >> age;`.
- **`std::getline`**: lee una línea entera con sus espacios. Ejemplo: `std::getline(std::cin, line);`.
- **`std::ws`**: se salta espacios y saltos pendientes antes de leer.
- **Concatenar**: pegar textos con `+`. Ejemplo: `"ab" + std::string("c")` da `abc`.
- **`std::stoi` / `std::stod`**: texto a `int` / `double`. Ejemplo: `std::stoi("42")`.
- **`std::to_string`**: número a texto. Ejemplo: `std::to_string(7)`.
- **`static_cast`**: conversión explícita entre tipos. Ejemplo: `static_cast<int>(9.99)` da `9`.
