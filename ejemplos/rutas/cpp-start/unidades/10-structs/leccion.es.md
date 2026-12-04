<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Structs

Un estudiante tiene nombre y nota. Un producto tiene nombre, precio y cantidad. Hasta ahora tendrías que llevar esos datos en variables sueltas o en vectores separados. Un **struct** te deja crear tu propio tipo que agrupa varios datos relacionados.

## Definir un struct y usar sus campos

Escribes `struct`, un nombre y, entre llaves, los datos que lleva. Cada dato es un **campo**. El struct se define fuera de `main`, arriba, y termina con `;` después de la llave.

```cpp run
#include <iostream>
#include <string>

struct Student {
    std::string name;
    int score;
};

int main() {
    Student s;
    s.name = "Ana";
    s.score = 87;
    std::cout << s.name << " " << s.score << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué línea sale?

`Student` es ahora un tipo, como `int`. `Student s;` crea una variable de ese tipo, y con el punto llegas a cada campo: `s.name`, `s.score`.

## Crear con llaves

Puedes dar todos los campos de golpe, entre llaves y en el mismo orden en que los definiste.

```cpp run
#include <iostream>
#include <string>

struct Point {
    int x;
    int y;
};

int main() {
    Point a{2, 3};
    Point b{-1, 5};
    std::cout << a.x + b.x << " " << a.y + b.y << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué dos números salen?

## Structs y funciones

Un struct se pasa a una función como cualquier otro valor. Si solo se lee, usa `const &`, como viste en la unidad 9. Una función también puede devolver un struct entero.

```cpp run
#include <iostream>
#include <string>

struct Student {
    std::string name;
    int score;
};

void show(const Student& s) {
    std::cout << s.name << ": " << s.score << '\n';
}

Student withBonus(Student s, int bonus) {
    s.score = s.score + bonus;
    return s;
}

int main() {
    Student ana{"Ana", 80};
    Student better = withBonus(ana, 5);
    show(ana);
    show(better);
    return 0;
}
```

Predice antes de ejecutar: ¿cambia la nota de `ana`?

## Vectores de structs

Aquí los structs brillan: un `std::vector<Student>` es una lista de estudiantes, cada uno con todos sus datos juntos.

```cpp run
#include <iostream>
#include <string>
#include <vector>

struct Student {
    std::string name;
    int score;
};

int main() {
    std::vector<Student> group;
    group.push_back({"Ana", 87});
    group.push_back({"Luis", 92});
    group.push_back({"Eva", 78});
    Student best = group[0];
    for (const Student& s : group) {
        if (s.score > best.score) {
            best = s;
        }
    }
    std::cout << best.name << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿quién tiene la mejor nota?

## Funciones miembro

Un struct también puede llevar funciones dentro. Una **función miembro** usa directamente los campos del struct, sin recibirlos como parámetros, y se llama con el punto: `r.area()`.

```cpp run
#include <iostream>

struct Rectangle {
    int width;
    int height;

    int area() const {
        return width * height;
    }

    void grow(int amount) {
        width += amount;
        height += amount;
    }
};

int main() {
    Rectangle r{3, 4};
    std::cout << r.area() << '\n';
    r.grow(1);
    std::cout << r.area() << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué dos áreas salen?

El `const` después de `area()` promete que esa función solo lee los campos. Ponlo en las funciones que no cambian nada: así se pueden llamar también sobre un `const Student&`. `grow` cambia campos, así que no lleva `const`.

## Errores típicos

Olvidar el `;` después de la llave del struct:

```text
main.cpp:6:2: error: expected ';' after struct definition
    6 | }
      |  ^
      |  ;
```

El compilador te dice dónde falta y qué falta. Es el único sitio donde una llave de cierre lleva `;` en esta ruta.

Usar un campo que no existe:

```text
main.cpp:10:20: error: 'struct Point' has no member named 'z'
```

`Point` solo tiene `x` e `y`. Suele ser una errata: revisa cómo escribiste el campo en la definición.

Dar los valores entre llaves en otro orden: `Student s{87, "Ana"}` no compila, porque el primer campo es un texto. El orden de las llaves sigue el orden de la definición.

## Palabras nuevas

- **Struct**: tipo propio que agrupa varios datos. Ejemplo: `struct Point { int x; int y; };`.
- **Campo**: cada dato dentro de un struct. Ejemplo: `score`.
- **Operador punto**: llega a un campo o función del struct. Ejemplo: `s.name`.
- **Función miembro**: función definida dentro del struct. Ejemplo: `r.area()`.
- **`const` en una función miembro**: promete que la función no cambia los campos.
