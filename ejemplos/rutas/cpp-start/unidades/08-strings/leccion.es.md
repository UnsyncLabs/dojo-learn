<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Trabajar con texto

Ya usas `std::string` para guardar palabras y frases. Por dentro, un `std::string` se parece mucho a un vector: es una fila de caracteres (`char`), cada uno con su índice. Casi todo lo que aprendiste en la unidad 7 vale aquí.

## Índices y size

`text.size()` dice cuántos caracteres tiene el texto, espacios incluidos. `text[i]` es el carácter en la posición `i`, empezando en 0.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string text = "Dojo";
    std::cout << text.size() << '\n';
    std::cout << text[0] << '\n';
    std::cout << text[text.size() - 1] << '\n';
    text[0] = 'M';
    std::cout << text << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué palabra sale al final?

Un carácter suelto va entre comillas simples, `'M'`. Un texto va entre comillas dobles, `"M"`. No son lo mismo: el primero es un `char` y el segundo un `std::string`.

## Recorrer un texto

Con un for por rango visitas cada carácter. Así puedes contar o buscar.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string text = "banana split";
    int count = 0;
    for (char c : text) {
        if (c == 'a') {
            count++;
        }
    }
    std::cout << count << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuántas `a` cuenta?

Si necesitas la posición, usa el `for` con índice, igual que en un vector: `for (int i = 0; i < text.size(); i++)`.

## Unir y comparar

El operador `+` **concatena**, es decir, pega dos textos en uno nuevo. `+=` añade al final del que ya tienes. `==` compara si dos textos son iguales, letra a letra.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string first = "Ada";
    std::string last = "Lovelace";
    std::string full = first + " " + last;
    std::cout << full << '\n';
    std::string stars = "";
    for (int i = 0; i < 3; i++) {
        stars += "*";
    }
    std::cout << stars << '\n';
    std::cout << (first == "ada") << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿la última línea es 1 o 0? Fíjate en la mayúscula.

Las mayúsculas cuentan: `"Ada"` y `"ada"` son textos distintos.

## substr: cortar un trozo

`text.substr(pos, len)` devuelve un texto nuevo con hasta `len` caracteres a partir de la posición `pos`. Si no pones `len`, llega hasta el final.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string date = "2026-12-03";
    std::cout << date.substr(0, 4) << '\n';
    std::cout << date.substr(5, 2) << '\n';
    std::cout << date.substr(8) << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué tres trozos salen?

El texto original no cambia: `substr` hace una copia del trozo.

## find: buscar dentro de un texto

`text.find(what)` devuelve la posición donde empieza la primera aparición de `what`. Si no lo encuentra, devuelve un valor especial llamado `std::string::npos`, que significa "no está". Aquí `auto` deja que el compilador elija el tipo que devuelve `find`.

```cpp run
#include <iostream>
#include <string>

int main() {
    std::string email = "ana@dojo.dev";
    auto at = email.find('@');
    if (at == std::string::npos) {
        std::cout << "not found" << '\n';
        return 0;
    }
    std::cout << at << '\n';
    std::cout << email.substr(0, at) << '\n';
    std::cout << email.substr(at + 1) << '\n';
    if (email.find("xyz") == std::string::npos) {
        std::cout << "not found" << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿en qué posición está la `@`?

`find` y `substr` juntos son la forma habitual de partir un texto: buscas el separador y cortas a cada lado. Compara siempre con `std::string::npos` antes de usar la posición, por si el separador no está.

## Errores típicos

Comparar un carácter con un texto entre comillas dobles:

```text
main.cpp:6:14: error: ISO C++ forbids comparison between pointer and integer [-fpermissive]
    6 |     if (s[0] == "h") {
```

`s[0]` es un `char` y `"h"` es un texto. El mensaje habla de punteros porque así ve C++ las comillas dobles por dentro. Arreglo: usa comillas simples, `s[0] == 'h'`.

Cortar a partir de una posición que no existe:

```text
terminate called after throwing an instance of 'std::out_of_range'
  what():  basic_string::substr: __pos (which is 10) > this->size() (which is 5)
```

Pediste empezar en la posición 10 de un texto de 5 caracteres. El programa compila, pero se para al ejecutarse. Arreglo: comprueba la posición con `size()`, o con `npos` si viene de `find`.

Leer una frase con `std::cin >>`: solo llega la primera palabra. Para leer la línea entera usa `std::getline`, como viste en la unidad 3.

## Palabras nuevas

- **Carácter**: una sola letra, cifra o símbolo, de tipo `char`. Ejemplo: `'a'`.
- **Concatenar**: unir textos con `+`. Ejemplo: `first + " " + last`.
- **`substr`**: copia un trozo del texto. Ejemplo: `date.substr(0, 4)`.
- **`find`**: devuelve la posición de lo que buscas. Ejemplo: `email.find('@')`.
- **`std::string::npos`**: valor que devuelve `find` cuando no encuentra nada.
