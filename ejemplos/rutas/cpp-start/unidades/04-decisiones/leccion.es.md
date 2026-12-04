<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Decisiones

Hasta ahora tus programas hacían siempre lo mismo, línea tras línea. Con `if` el programa elige qué camino seguir según los datos.

## if: hacer algo solo si se cumple

Una **condición** es una pregunta que da `true` (verdadero) o `false` (falso), como `temperature > 30`. `if` ejecuta el bloque entre llaves solo si la condición es verdadera. Un **bloque** es un grupo de instrucciones entre `{ }`.

```cpp run
#include <iostream>

int main() {
    int temperature = 34;
    if (temperature > 30) {
        std::cout << "hot" << '\n';
    }
    std::cout << "done" << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué sale? ¿Y si cambias 34 por 20?

La condición va siempre entre paréntesis. `done` sale siempre, porque está fuera del bloque.

## Comparaciones

| Operador | Pregunta | Ejemplo verdadero |
|---|---|---|
| `==` | ¿es igual? | `3 == 3` |
| `!=` | ¿es distinto? | `3 != 4` |
| `<` / `>` | ¿menor? / ¿mayor? | `2 < 5` |
| `<=` / `>=` | ¿menor o igual? / ¿mayor o igual? | `5 >= 5` |

Ojo: `==` compara y `=` asigna. Son cosas distintas. También puedes comparar `std::string` con `==`, por ejemplo `answer == "yes"`.

## else y else if: varios caminos

`else` es el camino de "si no". `else if` añade otra pregunta. C++ revisa las condiciones de arriba abajo y ejecuta **solo el primer** bloque cuya condición es verdadera. Si ninguna lo es, ejecuta el `else`, si existe.

```cpp run
#include <iostream>

int main() {
    int score = 75;
    if (score >= 90) {
        std::cout << "A" << '\n';
    } else if (score >= 70) {
        std::cout << "B" << '\n';
    } else if (score >= 50) {
        std::cout << "C" << '\n';
    } else {
        std::cout << "F" << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: 75 cumple `score >= 70` y también `score >= 50`. ¿Cuántas letras salen?

Sale solo `B`. En cuanto un camino se cumple, los demás se saltan. Por eso el orden importa: pon primero la condición más exigente.

## Combinar condiciones: &&, || y !

- `&&` (y): verdadero si **las dos** partes son verdaderas.
- `||` (o): verdadero si **al menos una** parte es verdadera.
- `!` (no): da la vuelta a la condición.

```cpp run
#include <iostream>

int main() {
    int age = 16;
    bool withAdult = true;
    if (age >= 13 && age <= 19) {
        std::cout << "teen" << '\n';
    }
    if (age >= 18 || withAdult) {
        std::cout << "can enter" << '\n';
    }
    if (!withAdult) {
        std::cout << "alone" << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿cuáles de las tres líneas salen?

Para preguntar "¿está entre 13 y 19?" escribe dos comparaciones unidas con `&&`. En matemáticas se escribe `13 <= age <= 19`, pero en C++ eso no funciona como esperas (lo ves abajo).

## Par o impar con %

Un uso muy común: `n % 2 == 0` es verdadero cuando `n` es par, porque el resto de dividir entre 2 es 0.

```cpp run
#include <iostream>

int main() {
    int n = 7;
    if (n % 2 == 0) {
        std::cout << "even" << '\n';
    } else {
        std::cout << "odd" << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿qué sale con 7? ¿Y con 0?

## Errores típicos

Un `;` justo después del `if`:

```cpp
if (age >= 18);
{
    std::cout << "adult\n";
}
else {
```

```text
main.cpp:9:5: error: 'else' without a previous 'if'
```

El `;` termina el `if` ahí mismo, con un cuerpo vacío. El bloque de debajo queda suelto y el `else` ya no tiene `if`. Arreglo: quita el `;` después del paréntesis.

Escribir `=` en lugar de `==`: `if (x = 5)` compila, pero **guarda** 5 en `x` y la condición siempre es verdadera. Dojo no muestra aviso. En tu ordenador, con `g++ -Wall`, verías:

```text
warning: suggest parentheses around assignment used as truth value [-Wparentheses]
```

"Aviso: usas una asignación como condición". Arreglo: escribe `==`.

Encadenar comparaciones: `if (1 < x < 5)` compila y da verdadero incluso con `x = 7`. C++ calcula `1 < x` (da `true`, que vale 1) y luego `1 < 5`. Con `-Wall` avisa: `comparisons like 'X<=Y<=Z' do not have their mathematical meaning`. Arreglo: `1 < x && x < 5`.

## Palabras nuevas

- **Condición**: pregunta que da `true` o `false`. Ejemplo: `score >= 90`.
- **Bloque**: instrucciones entre llaves `{ }`.
- **`if` / `else if` / `else`**: elegir un camino según condiciones.
- **Operador de comparación**: `==`, `!=`, `<`, `>`, `<=`, `>=`.
- **`&&`**: y. **`||`**: o. **`!`**: no.
- **Aviso** (warning): mensaje del compilador que no impide compilar pero señala algo sospechoso.
- **Par / impar**: `n % 2 == 0` / `n % 2 != 0`.
