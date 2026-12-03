<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Tu primer programa

En esta unidad escribes texto en la consola y decides dónde termina cada línea. La **consola** es la ventana de texto donde aparece la salida del programa. También vas a entender el molde que rodea a todo programa de C++.

## El molde de siempre

Todo programa de esta ruta empieza igual:

```cpp run
#include <iostream>

int main() {
    std::cout << "Hi" << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿sale `Hi` con comillas o sin ellas?

Pieza a pieza:

- `#include <iostream>` trae las herramientas de entrada y salida, como `std::cout`. Sin esta línea, el compilador no sabe qué es `std::cout`.
- `int main()` es el punto de partida. El programa empieza a ejecutarse en la primera línea dentro de sus llaves `{ }`.
- `return 0;` termina `main` y avisa al sistema de que todo fue bien. El `int` de delante significa que `main` devuelve un número entero, ese `0`.
- `std::` es como un apellido: indica que `cout` viene de la biblioteca estándar de C++, la colección de herramientas que trae el lenguaje.

Algunos tutoriales escriben `using namespace std;` para no repetir `std::`, pero aquí lo escribimos siempre porque así se ve de dónde viene cada nombre y evitas choques con nombres tuyos cuando el programa crece.

Es normal que esto no quede claro del todo. Las funciones como `main` se explican en la unidad 6. Por ahora, copia el molde y escribe tu código entre las llaves.

## Escribir con std::cout y <<

`std::cout` es la salida de la consola. El operador `<<` empuja lo que tiene a la derecha hacia esa salida. Un **operador** es un símbolo que hace una operación, como `+` o `<<`. Puedes encadenar varios `<<` en la misma instrucción. Una **instrucción** es una orden completa y termina en `;`.

```cpp run
#include <iostream>

int main() {
    std::cout << "Score: " << 42 << '\n';
    std::cout << "A" << "B" << "C" << '\n';
    return 0;
}
```

Predice antes de ejecutar: ¿hay espacio entre `Score:` y `42`? ¿Y entre `A`, `B` y `C`?

Los textos entre comillas dobles se llaman **cadenas** (`"Score: "`). Se imprimen tal cual, espacios incluidos. Los números sin comillas, como `42`, también se pueden imprimir. C++ nunca añade espacios por su cuenta: si los quieres, escríbelos dentro de las comillas.

## Terminar la línea: '\n' y std::endl

`std::cout` no salta de línea solo. Para terminar una línea tienes dos opciones:

- `'\n'`: el carácter de salto de línea. Va entre comillas simples porque es un solo carácter. También puede ir dentro de una cadena: `"Hi\n"`.
- `std::endl`: salta de línea y además vacía la salida, es decir, la manda a la pantalla en ese momento. Es un poco más lento.

Los dos producen la misma salida. En esta ruta usamos sobre todo `'\n'`.

```cpp run
#include <iostream>

int main() {
    std::cout << "one";
    std::cout << "two" << '\n';
    std::cout << "three" << std::endl;
    std::cout << '\n';
    std::cout << "four\nfive\n";
    return 0;
}
```

Predice antes de ejecutar: ¿cuántas líneas salen? ¿Dónde queda una línea vacía?

## Comentarios

Un **comentario** es texto para personas: el compilador lo ignora. `//` comenta hasta el final de la línea. `/* ... */` comenta todo lo que hay en medio, aunque ocupe varias líneas.

```cpp run
#include <iostream>

int main() {
    // Title of the report
    std::cout << "Report" << '\n';
    /* The next line is turned off:
    std::cout << "Draft" << '\n';
    */
    std::cout << "End" << '\n'; // last line
    return 0;
}
```

Predice antes de ejecutar: ¿aparece `Draft` en la salida?

Los comentarios sirven para explicar la intención y para apagar código mientras pruebas algo, sin borrarlo.

## Errores típicos

Si olvidas `#include <iostream>`:

```text
main.cpp:2:10: error: 'cout' is not a member of 'std'
note: 'std::cout' is defined in header '<iostream>'; this is probably fixable by adding '#include <iostream>'
```

Significa: "no conozco `cout` dentro de `std`". La nota te da el arreglo: añade `#include <iostream>` arriba.

Si escribes `cout` sin `std::`:

```text
main.cpp:4:5: error: 'cout' was not declared in this scope; did you mean 'std::cout'?
```

"Declarado" quiere decir que el compilador conoce ese nombre. Arreglo: escribe `std::cout`.

Si olvidas cerrar una llave `}`:

```text
main.cpp:5:14: error: expected '}' at end of input
main.cpp:3:12: note: to match this '{'
```

El compilador llegó al final del archivo esperando un `}`. La nota indica qué `{` quedó abierta.

Y un error sin mensaje: si olvidas `'\n'`, todo sale pegado en una línea. El compilador no se queja, pero Dojo marcará la salida como distinta.

## Palabras nuevas

- **Consola**: ventana de texto donde aparece la salida.
- **Molde**: `#include <iostream>`, `int main() { ... }` y `return 0;`, las líneas de siempre.
- **Biblioteca estándar**: herramientas que trae C++. Ejemplo: `std::cout`.
- **Operador**: símbolo que hace una operación. Ejemplo: `<<`.
- **Instrucción**: orden completa que termina en `;`. Ejemplo: `return 0;`.
- **Cadena**: texto entre comillas dobles. Ejemplo: `"Hi"`.
- **Salto de línea**: `'\n'` o `std::endl`, terminan la línea actual.
- **Comentario**: texto que el compilador ignora. Ejemplo: `// note`.
