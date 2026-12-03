<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Vectores

Hasta ahora cada variable guardaba un solo valor. Si tienes las notas de 30 personas, no quieres 30 variables. Un **vector** es una variable que guarda una fila de valores del mismo tipo, uno detrás de otro.

## Crear un vector y leer por índice

Para usarlo, añade `#include <vector>` arriba. Entre `< >` va el tipo de lo que guarda: `std::vector<int>` guarda enteros.

Cada valor del vector es un **elemento**, y cada elemento tiene una posición llamada **índice**. El primer índice es 0, no 1.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92};
    std::cout << scores[0] << '\n';
    std::cout << scores[2] << '\n';
    scores[1] = 88;
    std::cout << scores[1] << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué tres números salen?

`scores[1] = 88;` cambia el segundo elemento. Con corchetes lees y también escribes.

## size: cuántos elementos hay

`scores.size()` devuelve cuántos elementos tiene el vector. Con un `for` de 0 a `size()` recorres todos los índices.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92, 60};
    std::cout << "count " << scores.size() << '\n';
    for (int i = 0; i < scores.size(); i++) {
        std::cout << i << ": " << scores[i] << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿cuál es el último índice que se imprime?

Si un vector tiene 4 elementos, sus índices van de 0 a 3. Por eso la condición es `i < scores.size()` y no `<=`.

## push_back: añadir al final

Un vector puede empezar vacío y crecer. `push_back(valor)` añade un elemento al final.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> squares;
    for (int n = 1; n <= 5; n++) {
        squares.push_back(n * n);
    }
    std::cout << squares.size() << '\n';
    std::cout << squares[4] << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuánto vale `squares.size()`? ¿Y `squares[4]`?

Así se leen datos de la entrada: primero lees cuántos vienen, y luego cada valor va al vector con `push_back`. Este trozo necesita entrada, por eso no se ejecuta aquí:

```cpp
int n;
std::cin >> n;
std::vector<int> values;
for (int i = 0; i < n; i++) {
    int value;
    std::cin >> value;
    values.push_back(value);
}
```

## for por rango: recorrer sin índices

Cuando solo quieres leer cada elemento y no te importa su posición, el **for por rango** es más corto. Se lee "para cada `value` en `scores`".

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92, 60};
    int total = 0;
    for (int value : scores) {
        total += value;
    }
    std::cout << total << '\n';
    std::cout << total / scores.size() << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué suma y qué media entera salen?

En cada vuelta, `value` es una **copia** del elemento. Si cambias `value`, el vector no cambia. Para modificar elementos usa el `for` con índice y `scores[i] = ...`. En la unidad 9 verás otra forma.

## Vectores de otros tipos

El mismo molde vale para cualquier tipo: `std::vector<double>`, `std::vector<std::string>`, `std::vector<char>`.

```cpp run
#include <iostream>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> names = {"ana", "luis"};
    names.push_back("eva");
    for (std::string name : names) {
        std::cout << name << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿en qué orden salen los nombres?

## Errores típicos

Olvidar `#include <vector>`:

```text
main.cpp:4:10: error: 'vector' is not a member of 'std'
main.cpp:2:1: note: 'std::vector' is defined in header '<vector>'; this is probably fixable by adding '#include <vector>'
```

El compilador no conoce `std::vector` porque falta el archivo que lo define. La nota te dice el arreglo exacto.

Leer fuera del vector. Con corchetes, `scores[3]` en un vector de 3 elementos no da error: devuelve basura o el programa se cuelga. Si usas `scores.at(3)`, que es como los corchetes pero comprueba el índice, el programa se para con un mensaje claro:

```text
terminate called after throwing an instance of 'std::out_of_range'
  what():  vector::_M_range_check: __n (which is 3) >= this->size() (which is 3)
```

Significa: pediste el índice 3, pero el tamaño es 3, así que el último índice válido es 2. Revisa la condición del bucle (`<`, no `<=`).

Usar un índice en un vector vacío: si no hiciste `push_back`, el vector tiene tamaño 0 y no hay ningún índice válido.

## Palabras nuevas

- **Vector**: fila de valores del mismo tipo. Ejemplo: `std::vector<int> scores;`.
- **Elemento**: cada valor guardado en el vector.
- **Índice**: posición de un elemento, empezando en 0. Ejemplo: `scores[0]`.
- **`size()`**: devuelve cuántos elementos hay.
- **`push_back`**: añade un elemento al final. Ejemplo: `scores.push_back(75);`.
- **For por rango**: bucle que recorre cada elemento sin índice. Ejemplo: `for (int value : scores)`.
- **`at()`**: como los corchetes, pero se para con un mensaje si el índice no existe.
