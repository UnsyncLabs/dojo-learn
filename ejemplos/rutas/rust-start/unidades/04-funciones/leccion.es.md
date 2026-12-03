<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Funciones y expresiones

**Función**. Grupo de instrucciones con un nombre. Puedes llamar a `area` con distintas medidas.

Cuando un programa repite el mismo cálculo con datos distintos, puedes darle un nombre a ese cálculo y llamarlo varias veces. Una función aclara qué valores necesita y cuál entrega a quien la llama.

## Declara entradas y salida

**Parámetro**. Nombre y tipo de un dato que la función espera. En `fn area(width: i32)`, `width` es un parámetro.

Escribe `fn` seguido del nombre y declara el tipo de cada parámetro entre paréntesis. La flecha `->` anuncia el tipo del resultado. Al llamar la función, escribe los argumentos en el mismo orden que sus parámetros. Un nombre como `per_crate` indica qué cuenta cada argumento. Puedes guardar el resultado, usarlo en otro cálculo o pasarlo a `println!`. La definición puede aparecer antes o después de `main`. El cuerpo de la función se ejecuta cada vez que la llamas.

```rust run
fn capacity(crates: i32, per_crate: i32) -> i32 {
    crates * per_crate
}

fn main() {
    let total = capacity(4, 6);
    println!("{}", total);
    println!("{}", capacity(0, 6));
}
```

Predice antes de ejecutar: ¿qué devuelve cada llamada? ¿Qué cambia si pasas 1 como cantidad de cajas en la segunda?

Comprueba la salida del ejemplo.

```text
24
0
```

## Devuelve una expresión

**Expresión**. Código que produce un valor. `3 + 4` produce `7`.

La última expresión de un bloque, sin punto y coma, le da su valor. Esto también se aplica al cuerpo de una función. Si quieres salir antes, usa `return` con el valor que quieres devolver. Esa salida anticipada es útil para un caso especial. A partir de ahí puedes escribir el cálculo habitual. Lleva el `println!` a quien llama si quieres usar el resultado dos veces o mostrarlo con otro formato.

```rust run
fn price(tickets: i32) -> i32 {
    if tickets == 0 {
        return 0;
    }
    tickets * 3 + 2
}

fn main() {
    println!("{}", price(0));
    println!("{}", price(4));
}
```

Predice antes de ejecutar: ¿en cuál de las llamadas se cobra el recargo de 2? ¿Se llega a la última expresión en las dos llamadas?

Comprueba la salida del ejemplo.

```text
0
14
```

## Limita el alcance de un nombre

**Alcance**. Parte del código donde puedes usar un nombre. Un nombre de un bloque interior deja de estar disponible al salir.

Un valor declarado dentro de un bloque queda disponible desde su declaración hasta la llave que lo cierra. Puedes guardar el valor que produce el bloque en un nombre de fuera. Una función también tiene su propio ámbito. Pasa por parámetro los datos que la función necesita de `main`. Al leer un cálculo, mira dónde se declara cada dato y cuál es la expresión final. Así encontrarás qué es temporal y qué se conserva.

```rust run
fn main() {
    let count = 5;
    let total = {
        let fee = 2;
        count * 4 + fee
    };
    println!("{}", total);
}
```

Predice antes de ejecutar: ¿qué valor guarda total? ¿Qué nombre dejará de estar disponible al cerrar el bloque?

Comprueba la salida del ejemplo.

```text
22
```

## Errores típicos

En una función que promete devolver `i32`, terminar el cuerpo con `width * depth;` deja como resultado `()`, el valor sin datos. Quita el punto y coma para devolver el producto. El mensaje se ve así.

```text
error[E0308]: mismatched types
```

- Al usar un nombre local fuera de su bloque aparece E0425, `cannot find value`. Revisa dónde empieza y termina el ámbito.
- Invertir dos argumentos del mismo tipo compila. Comprueba el orden con valores distintos, como 4 y 6.

## Para practicar

- Escribe una función que calcule cuántos huevos hay en varias cajas de seis y varias cajas de doce.
- Calcula la puntuación de varias rondas con una función que duplique los puntos en la última ronda.

## Palabras nuevas

- **Función**. Grupo de instrucciones con un nombre.
- **Parámetro**. Nombre y tipo de un dato que la función espera.
- **Expresión**. Código que produce un valor.
- **Alcance**. Parte del código donde puedes usar un nombre.
