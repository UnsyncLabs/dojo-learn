<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Antes de programar

## Da dos instrucciones

Un **programa** es una lista de instrucciones que la computadora sigue literalmente, como una receta. En este ejemplo, la primera instrucción escribe `Hello` y la segunda escribe `Dojo`. Si cambias una letra, cambia lo que aparece.

```rust run
fn main() {
    println!("Hello");
    println!("Dojo");
}
```

Predice antes de ejecutar: ¿cuál de las dos palabras aparecerá primero?

Rust necesita un **compilador**, un programa que revisa y traduce tus instrucciones antes de ejecutarlas. Aquí el compilador es `rustc`. Si algo está mal, detiene la traducción y señala dónde mirar. La línea `fn main() {` indica el inicio del programa y `}` marca el final. Estas líneas forman el molde que verás en la unidad 1. Dentro del molde, `println!` muestra el texto y el punto y coma cierra esa instrucción.

## Escribe un dato para tu programa

La **salida** es lo que muestra el programa, como las dos líneas del primer ejemplo. La **entrada** es el dato que el programa recibe, como un número que tú escribes.

Para este ejemplo escribe `7` en el cuadro de entrada antes de pulsar **Run**. La salida es una línea con `7`.

```rust run
fn main() {
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    let number: i32 = line.trim().parse().unwrap();
    println!("{number}");
}
```

Predice antes de ejecutar: ¿qué saldría si escribes `-3`?

`read_line` guarda lo que escribiste en `line`. `trim()` quita espacios de los extremos y el salto de línea. `parse()` convierte el texto en un entero, un número sin parte decimal. `i32` es un tipo de entero de Rust. `unwrap()` toma el resultado de cada paso o detiene el programa si falló. Por ahora puedes copiar el molde. Las unidades 2, 6 y 10 explican sus piezas.

## Lee el primer error

Un **error** es un problema que detiene el programa o impide que empiece. Mira esta versión con un carácter de menos:

```rust
fn main() {
    println!("Hello")
    println!("Dojo");
}
```

Busca el archivo y el número de línea en el mensaje. Luego lee la descripción y mira dónde apunta el símbolo `^`. A veces debes corregir el final de la línea anterior.

```text
main.rs:2:22
error: expected `;`, found `println`
```

En `main.rs:2:22`, el 2 indica la línea y el 22 la columna, la posición dentro de la línea. La palabra `expected` dice qué esperaba: un punto y coma. Añádelo al final de la primera instrucción. Ejecuta otra vez para comprobar el arreglo.

## Practica en Dojo

1. Lee el ejemplo y predice qué va a salir.
2. Pulsa **Probar en la mesa** para copiar el ejemplo al editor. Pulsa **Run** y compara la salida con tu predicción.
3. Cambia el texto o el número en el editor y prueba otra vez.
4. Abre un reto y sigue los pasos numerados del código inicial. Los **comentarios** son notas para ti y no se ejecutan. Empiezan con `//`.
5. Si te atoras, lee una **pista**. En los retos Dojo prueba tu código con varios datos. Respeta las palabras, mayúsculas y número de líneas que pide el enunciado.

## Errores típicos

```text
ParseIntError { kind: InvalidDigit }
```

Si escribes `seven` como entrada, la conversión falla y el mensaje incluye este texto. Escribe las cifras, por ejemplo `7`, y vuelve a ejecutar.

## Palabras nuevas

- **Programa**: instrucciones que sigue la computadora. Por ejemplo, mostrar un saludo.
- **Compilador**: programa que revisa y traduce el código antes de ejecutarlo.
- **Entrada**: dato que recibe el programa. Por ejemplo, `7` en el cuadro de entrada.
- **Salida**: lo que muestra el programa. Por ejemplo, una línea con `Hello`.
- **Error**: un problema que impide continuar. El mensaje señala dónde buscar.
- **Comentario**: una nota que se ignora al ejecutar el programa.
