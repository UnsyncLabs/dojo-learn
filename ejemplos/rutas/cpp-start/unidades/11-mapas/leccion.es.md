<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Mapas

En un vector buscas por posición: `scores[2]`. Pero muchas veces quieres buscar por nombre: "¿qué nota tiene Ana?". Un **mapa** guarda parejas de **clave** y **valor**, y te deja llegar al valor a partir de su clave, como un diccionario: buscas la palabra y encuentras su definición.

## Claves y valores

Añade `#include <map>`. Entre `< >` van dos tipos: el de la clave y el del valor. `std::map<std::string, int>` asocia textos con enteros.

```cpp run
#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> ages;
    ages["ana"] = 20;
    ages["luis"] = 34;
    ages["ana"] = 21;
    std::cout << ages["ana"] << '\n';
    std::cout << ages.size() << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué edad tiene `ana`? ¿Cuántas parejas hay?

Cada clave aparece una sola vez. Si asignas a una clave que ya existe, cambias su valor; no se crea otra pareja.

## Recorrer un mapa en orden

Un for por rango visita todas las parejas, y siempre en orden de clave: alfabético para textos, de menor a mayor para números. No importa en qué orden las metiste.

```cpp run
#include <iostream>
#include <map>
#include <string>

int main() {
    std::map<std::string, int> stock;
    stock["pear"] = 4;
    stock["apple"] = 10;
    stock["melon"] = 1;
    for (const auto& entry : stock) {
        std::cout << entry.first << " " << entry.second << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿qué fruta sale primero?

`entry.first` es la clave y `entry.second` el valor. `auto` le pide al compilador que escriba el tipo por ti; aquí el tipo completo es largo y no aporta nada.

## Contar con un mapa

Si usas `[]` con una clave que no existe, el mapa la crea con el valor 0 (o un texto vacío). Eso hace que contar sea muy fácil: `counts[word]++` funciona tanto la primera vez como las siguientes.

```cpp run
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::vector<std::string> votes = {"red", "blue", "red", "green", "red", "blue"};
    std::map<std::string, int> counts;
    for (const std::string& vote : votes) {
        counts[vote]++;
    }
    for (const auto& entry : counts) {
        std::cout << entry.first << " " << entry.second << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿cuántos votos tiene `red`? ¿En qué orden salen los colores?

## ¿Está la clave? count y find

Como `[]` crea claves, no sirve para preguntar si algo está: lo añadiría. Para eso usa `count(clave)`, que devuelve 1 si la clave está y 0 si no, sin crear nada.

```cpp run
#include <iostream>
#include <map>
#include <string>
#include <vector>

int main() {
    std::map<std::string, std::string> phones;
    phones["ana"] = "555-1234";
    std::vector<std::string> names = {"ana", "zoe"};
    for (const std::string& name : names) {
        if (phones.count(name) == 1) {
            std::cout << name << " " << phones[name] << '\n';
        } else {
            std::cout << name << " unknown" << '\n';
        }
    }
    std::cout << phones.size() << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuántas parejas tiene el mapa al final?

También existe `find(clave)`, que devuelve una posición dentro del mapa; si es igual a `phones.end()`, la clave no está. Hace lo mismo que `count` con más letras, así que en esta ruta usarás `count`.

## Errores típicos

Olvidar `#include <map>`:

```text
main.cpp:5:10: error: 'map' is not a member of 'std'
main.cpp:2:1: note: 'std::map' is defined in header '<map>'; this is probably fixable by adding '#include <map>'
```

Igual que con `<vector>`: añade el `#include` que te indica la nota.

Pedir con `at` una clave que no existe:

```text
terminate called after throwing an instance of 'std::out_of_range'
  what():  map::at
```

`at` no crea la clave, se para. Comprueba antes con `count`.

Usar una clave del tipo equivocado, como `ages[20]` en un mapa con claves de texto. El mensaje es muy largo; fíjate solo en la primera línea:

```text
main.cpp:7:9: error: no match for 'operator[]' (operand types are 'std::map<std::__cxx11::basic_string<char>, int>' and 'int')
```

Dice que no hay un `[]` que acepte un `int` en ese mapa. `basic_string<char>` es el nombre interno de `std::string`.

Leer con `[]` para mirar: no da error, pero crea parejas vacías que luego salen al recorrer el mapa.

## Palabras nuevas

- **Mapa**: colección de parejas clave y valor. Ejemplo: `std::map<std::string, int> ages;`.
- **Clave**: lo que usas para buscar. Cada clave aparece una vez. Ejemplo: `"ana"`.
- **Valor**: lo que guardas junto a la clave. Ejemplo: `20`.
- **`first` y `second`**: la clave y el valor de una pareja al recorrer el mapa.
- **`auto`**: deja que el compilador escriba el tipo de una variable.
- **`count`**: devuelve 1 si la clave está y 0 si no.
