<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Proyecto final: informe de notas

Combina decisiones, bucles, funciones, vectores, textos, referencias, structs y mapas en un programa.

## El problema

Una profesora apunta cada examen en una línea: el nombre del estudiante y su nota. El mismo nombre sale varias veces, una por examen. Quiere un informe con:

1. Una línea por estudiante, en orden alfabético: nombre, media entera y letra.
2. Una línea `best` con el nombre de la mejor media.
3. Una línea `passed X of Y`: cuántos aprueban (media de 50 o más) de cuántos hay.

La letra usa la escala de la unidad 4: `A` desde 90, `B` desde 75, `C` desde 50 y `F` por debajo.

## Paso 1: decide la forma de los datos

Guarda la suma de las notas de cada estudiante y su cantidad de exámenes en un struct. Usa un mapa con el nombre como clave para ordenar el informe alfabéticamente.

```cpp
struct Totals {
    int sum = 0;
    int count = 0;
};

std::map<std::string, Totals> totals;
```

El `= 0` da a cada campo un valor inicial. Así, cuando el mapa crea un `Totals` nuevo para un nombre que no había visto, empieza en cero.

## Paso 2: divide el trabajo en funciones

Ponle nombre a cada cálculo. Usa una función miembro de `Totals` para hallar la media y una función aparte para convertirla en letra.

## Paso 3: construye poco a poco

Primero escribe `letterFor`. Luego practica el resumen de una clase con un examen por estudiante. Después agrupa varios exámenes por estudiante y calcula sus medias. Por último añade las letras y las líneas de resumen. Prueba cada paso.

## El programa completo

Este ejemplo usa dos vectores para que puedas ejecutarlo sin teclear la entrada.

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

```text
ana 91 A
eva 40 F
luis 70 C
best ana
passed 2 of 3
```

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

Prueba con un estudiante, una clase en la que nadie aprueba, medias empatadas y notas de exactamente 90, 75 y 50. Prueba también una media de 89.5, que con división entera queda en 89.

## Errores típicos

Llamar a una función miembro sin `const` a través de una referencia `const`:

```text
main.cpp:12:27: error: passing 'const Totals' as 'this' argument discards qualifiers [-fpermissive]
main.cpp:6:9: note:   in call to 'int Totals::average()'
```

`entry` es `const auto&`, así que solo deja llamar a funciones que prometen no cambiar nada. Arreglo: añade `const` después de `average()`, como viste en la unidad 10.

La división entera por cero tiene comportamiento indefinido: el programa podría detenerse o dar un resultado inválido. Añade una nota a cada registro nuevo antes de calcular su media.

Errores sin mensaje: `>=` donde iba `>` en un empate, o una media que debería tener decimales. Compila y ejecuta, pero la salida no coincide. Compara tu salida con el caso línea a línea.

## Palabras nuevas

- **Valor inicial de un campo**: el `= 0` dentro de un struct. Ejemplo: `int sum = 0;`.
- **Caso borde**: dato en el límite de lo permitido, donde suelen esconderse los errores. Ejemplo: una nota de exactamente 50.
- **Construir por pasos**: añadir una parte, probarla y solo entonces seguir.
