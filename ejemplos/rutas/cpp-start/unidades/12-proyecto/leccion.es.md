<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Proyecto final: informe de notas

Ya tienes todas las piezas: variables, decisiones, bucles, funciones, vectores, textos, referencias, structs y mapas. En esta unidad las juntas en un programa completo. Lo nuevo no es ninguna instrucción, sino el método: cómo pasar de un enunciado largo a un programa que funciona.

## El problema

Una profesora apunta cada examen en una línea: el nombre del estudiante y su nota. El mismo nombre sale varias veces, una por examen. Quiere un informe con:

1. Una línea por estudiante, en orden alfabético: nombre, media entera y letra.
2. Una línea `best` con el nombre de la mejor media.
3. Una línea `passed X of Y`: cuántos aprueban (media de 50 o más) de cuántos hay.

La letra usa la escala de la unidad 4: `A` desde 90, `B` desde 75, `C` desde 50 y `F` por debajo.

## Paso 1: decide la forma de los datos

Antes de escribir código, pregúntate qué necesitas recordar. Para la media de cada estudiante basta con la suma de sus notas y cuántas tiene. Eso es un struct. Y como buscas por nombre y quieres el resultado en orden alfabético, los structs van en un mapa con el nombre como clave.

```cpp
struct Totals {
    int sum = 0;
    int count = 0;
};

std::map<std::string, Totals> totals;
```

El `= 0` da a cada campo un valor inicial. Así, cuando el mapa crea un `Totals` nuevo para un nombre que no había visto, empieza en cero.

## Paso 2: divide el trabajo en funciones

Cada tarea pequeña con nombre propio es más fácil de probar. Aquí salen dos: calcular la media y convertir una media en letra. La media es una función miembro de `Totals`; la letra, una función normal.

## Paso 3: construye poco a poco

No escribas todo de golpe. Primero lee los datos e imprime los totales, y comprueba que salen bien. Después añade la media y la letra. Después `best`. Por último `passed`. Si algo falla, sabes que está en lo último que añadiste. Los cuatro retos de esta unidad siguen ese mismo orden.

## El programa completo

Para que se pueda ejecutar aquí, los datos están escritos en dos vectores en vez de llegar por la entrada.

```cpp run
#include <iostream>
#include <map>
#include <string>
#include <vector>

struct Totals {
    int sum = 0;
    int count = 0;

    int average() const {
        return sum / count;
    }
};

char letterFor(int score) {
    if (score >= 90) {
        return 'A';
    } else if (score >= 75) {
        return 'B';
    } else if (score >= 50) {
        return 'C';
    }
    return 'F';
}

int main() {
    std::vector<std::string> names = {"luis", "ana", "luis", "eva", "ana"};
    std::vector<int> scores = {80, 95, 60, 40, 88};
    std::map<std::string, Totals> totals;
    for (int i = 0; i < names.size(); i++) {
        totals[names[i]].sum += scores[i];
        totals[names[i]].count++;
    }
    std::string best = "";
    int bestAverage = -1;
    int passed = 0;
    for (const auto& entry : totals) {
        int avg = entry.second.average();
        std::cout << entry.first << " " << avg << " " << letterFor(avg) << '\n';
        if (avg > bestAverage) {
            best = entry.first;
            bestAverage = avg;
        }
        if (avg >= 50) {
            passed++;
        }
    }
    std::cout << "best " << best << '\n';
    std::cout << "passed " << passed << " of " << totals.size() << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué media tiene `ana`? ¿Y `luis`? ¿Quién es `best`?

Fíjate en tres decisiones. `bestAverage` empieza en -1 para que cualquier media, incluso 0, lo supere. La comparación es `>` y no `>=`: como el mapa va en orden alfabético, en un empate se queda el primero. Y `totals.size()` cuenta estudiantes, no exámenes.

En los retos los datos llegan por la entrada. El bucle de lectura cambia así:

```cpp
int n;
std::cin >> n;
for (int i = 0; i < n; i++) {
    std::string name;
    int score;
    std::cin >> name >> score;
    totals[name].sum += score;
    totals[name].count++;
}
```

## Prueba los bordes

Un programa que funciona con el ejemplo puede fallar con datos raros. Antes de dar un reto por terminado, piensa en: un solo estudiante, todos suspensos, dos medias empatadas, una nota justo en el límite (90, 75, 50) y una media con decimales, como 89.5, que con división entera queda en 89.

## Errores típicos

Llamar a una función miembro sin `const` a través de una referencia `const`:

```text
main.cpp:12:27: error: passing 'const Totals' as 'this' argument discards qualifiers [-fpermissive]
main.cpp:6:9: note:   in call to 'int Totals::average()'
```

`entry` es `const auto&`, así que solo deja llamar a funciones que prometen no cambiar nada. Arreglo: añade `const` después de `average()`, como viste en la unidad 10.

Dividir entre cero: si `count` vale 0, `sum / count` para el programa. Aquí no pasa porque cada estudiante del mapa tiene al menos un examen, pero si creas entradas con `[]` solo para mirar, aparecerán estudiantes con `count` 0.

Errores sin mensaje: `>=` donde iba `>` en un empate, o una media que debería tener decimales. Compila y ejecuta, pero la salida no coincide. Compara tu salida con el caso línea a línea.

## Palabras nuevas

- **Valor inicial de un campo**: el `= 0` dentro de un struct. Ejemplo: `int sum = 0;`.
- **Caso borde**: dato en el límite de lo permitido, donde suelen esconderse los errores. Ejemplo: una nota de exactamente 50.
- **Construir por pasos**: añadir una parte, probarla y solo entonces seguir.
