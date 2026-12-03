<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Variables, mutabilidad y tipos

**Tipo**. Regla que dice qué valores admite un dato. `i32` admite enteros, como `-3`.

**Vínculo**. Asociación entre un nombre y un valor. `let score = 3;` vincula `score` al 3.

Un nombre deja claro qué representa cada valor, desde un contador de entradas hasta una medida de lluvia. Rust comprueba los tipos y te pide marcar los nombres cuyo valor vas a actualizar.

## Elige tipos para los datos

**Bit**. Dígito binario que vale 0 o 1. Un entero con más bits admite un intervalo mayor de valores.

Usa `let` para vincular un nombre a un valor. Puedes escribir el tipo después de dos puntos o dejar que Rust lo deduzca del resto del programa. `i32` e `i64` son enteros con signo, de 32 y 64 bits respectivamente. El segundo admite cantidades de mayor magnitud. Usa `f64` para medidas con parte decimal y escribe el decimal con punto. `bool` admite `true` y `false`, y `char` guarda un valor escalar Unicode, como una letra, y se escribe con comillas simples. Las cadenas de la unidad anterior llevan comillas dobles.

```rust run
fn main() {
    let level: i32 = -2;
    let visits: i64 = 3_000_000_000;
    let length: f64 = 2.5;
    let open: bool = true;
    let row: char = 'A';
    println!("{} {} {} {} {}", level, visits, length, open, row);
}
```

Predice antes de ejecutar: ¿aparecerán los guiones bajos del número de visitas en la salida?

Comprueba la salida del ejemplo.

```text
-2 3000000000 2.5 true A
```

## Actualiza o vuelve a declarar

**Mutable**. Que puedes cambiar. Con `let mut score = 3;` puedes asignar otro entero a `score`.

Una vinculación de `let` es inmutable por defecto. Con `let mut` puedes asignar otro valor del mismo tipo. El operador `=` guarda el resultado de la expresión de la derecha. Entre enteros, `/` descarta la parte fraccionaria hacia cero y `%` devuelve el resto. Si vuelves a escribir `let` con el mismo nombre, creas una nueva vinculación que oculta la anterior. Esto se llama sombreado. En el lado derecho aún puedes usar el valor anterior. La nueva vinculación puede incluso ser de otro tipo.

```rust run
fn main() {
    let mut tickets = 11;
    tickets = tickets + 2;
    let pairs = tickets / 2;
    println!("{} {}", pairs, tickets % 2);
    let pairs = "OK";
    println!("{}", pairs);
}
```

Predice antes de ejecutar: ¿cuántas parejas se forman y cuántas entradas sobran? ¿Qué imprimirá el nombre sombreado?

Comprueba la salida del ejemplo.

```text
6 1
OK
```

## Usa la receta de entrada

Para los retos de esta unidad, usa esta receta sin modificarla salvo por el nombre del número y su tipo. `String::new()` prepara un espacio de texto vacío y `read_line` agrega la siguiente línea a ese espacio. `&mut line` deja que la lectura lo cambie. `trim()` quita espacios de los extremos y el salto final. `parse()` convierte el texto al tipo de la anotación y `unwrap()` detiene el programa si la operación falla. En la unidad 10 verás el significado completo de esas llamadas y cómo manejar los fallos. Para leer otra línea, llama a `line.clear()` antes de repetir la receta. Escribe `8` en la caja de entrada de la mesa.

```rust run
fn main() {
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    let count: i32 = line.trim().parse().unwrap();
    println!("{}", count + 1);
}
```

Predice antes de ejecutar: ¿qué se imprime con 8? ¿Conservas el mismo número si escribes espacios a ambos lados del 8?

Comprueba la salida del ejemplo.

```text
9
```

## Errores típicos

Tras escribir `let score = 3;`, una asignación `score = 4;` falla porque el vínculo es inmutable. Usa `let mut score = 3;` si necesitas actualizarlo. El mensaje se ve así.

```text
error[E0384]: cannot assign twice to immutable variable `score`
```

- Un decimal en una variable declarada `i32` produce E0308, `mismatched types`. Revisa el tipo de la anotación y el literal.
- Si olvidas `clear()`, la lectura siguiente se pega al texto anterior. El texto combinado ya no representa el número de la segunda línea.

## Para practicar

- Lee un número entero de huevos y muestra cuántas cajas de seis se llenan y cuántos sobran.
- Lee una medida decimal, actualiza un total mutable y muestra el total después de sumar la medida dos veces.

## Palabras nuevas

- **Tipo**. Regla que dice qué valores admite un dato.
- **Vínculo**. Asociación entre un nombre y un valor.
- **Bit**. Dígito binario que vale 0 o 1.
- **Mutable**. Que puedes cambiar.
