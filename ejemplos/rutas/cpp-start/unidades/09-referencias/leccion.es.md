<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Referencias

En C++, cuando pasas un valor de un sitio a otro, normalmente se hace una **copia**. Esta unidad explica cuándo pasa eso, por qué a veces no lo quieres, y cómo evitarlo con referencias.

## Copiar es lo normal

```cpp run
#include <iostream>

int main() {
    int a = 5;
    int b = a;
    b = 99;
    std::cout << a << " " << b << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿cuánto vale `a` al final?

`int b = a;` crea una caja nueva con una copia del 5. Cambiar `b` no toca `a`.

## Una referencia es otro nombre

Una **referencia** es un segundo nombre para una variable que ya existe. Se declara con `&` detrás del tipo. No crea una caja nueva: las dos palabras señalan la misma caja.

```cpp run
#include <iostream>

int main() {
    int a = 5;
    int& r = a;
    r = 99;
    std::cout << a << " " << r << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿y ahora cuánto vale `a`?

## Paso por valor: la función recibe una copia

En la unidad 6 los parámetros eran copias. A eso se le llama **paso por valor**. Si la función cambia su parámetro, el original no se entera.

```cpp run
#include <iostream>

void addBonus(int score) {
    score = score + 10;
}

int main() {
    int score = 70;
    addBonus(score);
    std::cout << score << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿sale 70 u 80?

## Paso por referencia: la función cambia el original

Si añades `&` al parámetro, la función recibe una referencia a la variable de quien la llama. Eso es el **paso por referencia**: lo que cambie la función, cambia fuera.

```cpp run
#include <iostream>

void addBonus(int& score) {
    score = score + 10;
}

int main() {
    int score = 70;
    addBonus(score);
    std::cout << score << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿y ahora?

Solo cambió un carácter, el `&`. Úsalo cuando la función tenga que modificar algo, o cuando necesites devolver más de un resultado: `return` solo devuelve uno, pero puedes escribir los demás en parámetros por referencia.

## const &: sin copiar y sin cambiar

Copiar un `int` es barato. Copiar un vector con un millón de elementos, no. Cuando una función solo necesita **leer** un vector o un texto grande, pásalo como `const std::vector<int>&`. El `&` evita la copia y `const` promete que la función no lo va a cambiar; si lo intentas, el compilador te para.

```cpp run
#include <iostream>
#include <vector>

int sum(const std::vector<int>& values) {
    int total = 0;
    for (int value : values) {
        total += value;
    }
    return total;
}

int main() {
    std::vector<int> scores = {70, 85, 92};
    std::cout << sum(scores) << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿qué suma sale?

Regla práctica: `int`, `double`, `char` y `bool` por valor; vectores y textos por `const &` si solo se leen, y por `&` si la función los cambia.

## for por rango con referencia

En la unidad 7 viste que en `for (int value : scores)` cada `value` es una copia. Con `int&` cada vuelta trabaja sobre el elemento de verdad, así que puedes cambiarlo.

```cpp run
#include <iostream>
#include <vector>

int main() {
    std::vector<int> scores = {70, 85, 92};
    for (int& value : scores) {
        value = value + 5;
    }
    for (int value : scores) {
        std::cout << value << '\n';
    }
    return 0;
}
```

Predice antes de ejecutar: ¿qué tres números salen?

## Un apunte sobre punteros

C++ tiene otra herramienta parecida, los **punteros** (`int*`), que guardan la dirección de una variable en la memoria. Son más antiguos y más fáciles de usar mal. En esta ruta no los necesitas: las referencias cubren todo lo que vas a hacer.

## Errores típicos

Pasar un número suelto a un parámetro `int&`:

```text
main.cpp:8:12: error: cannot bind non-const lvalue reference of type 'int&' to an rvalue of type 'int'
main.cpp:3:18: note: initializing argument 1 of 'void addOne(int&)'
```

Una referencia necesita una variable a la que señalar, y `addOne(5)` le da solo un número. Arreglo: guarda el valor en una variable y pásala, o quita el `&` si la función no tiene que cambiar nada.

Cambiar algo que recibiste como `const &`:

```text
main.cpp:4:11: error: assignment of read-only reference 'limit'
```

Prometiste con `const` que no lo cambiarías. Arreglo: quita `const` si de verdad hay que cambiarlo, o trabaja sobre una copia.

Olvidar el `&` cuando la función debe modificar: compila sin avisos, pero el cambio se pierde al salir de la función. Si un valor "no cambia", revisa el `&`.

## Palabras nuevas

- **Copia**: caja nueva con el mismo valor. Cambiarla no toca la original.
- **Referencia**: otro nombre para una variable que ya existe. Ejemplo: `int& r = a;`.
- **Paso por valor**: la función recibe una copia. Ejemplo: `void f(int n)`.
- **Paso por referencia**: la función recibe la variable original. Ejemplo: `void f(int& n)`.
- **`const &`**: referencia de solo lectura, sin copia. Ejemplo: `const std::vector<int>& values`.
- **Puntero**: guarda la dirección de una variable. No lo usarás en esta ruta.
