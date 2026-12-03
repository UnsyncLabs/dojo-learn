<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Option, Result y entrada

En las unidades 2 y 3 usamos una receta para leer números. Ahora puedes distinguir una entrada ausente, una lectura correcta y un texto que no se convierte en número, y decidir cómo responde tu programa.

## Representa un dato ausente

**Option**. Tipo para un valor presente o ausente. `Some(7)` contiene 7 y `None` indica que no hay dato.

`Option<T>` es un enum con `Some(T)` para un dato presente y `None` para su ausencia. Aquí `T` se sustituye por el tipo concreto del dato. Por ejemplo, `get` sobre un arreglo devuelve una referencia en `Some` si el índice existe. Puedes abrir la variante con `match` o elegir un valor de reserva con `unwrap_or`. En el ejemplo, el valor presente es una referencia a un entero, así que el valor de reserva también es una referencia.

```rust run
fn main() {
    let temperatures = [8, 10];
    println!("{}", temperatures.get(0).unwrap_or(&-1));
    println!("{}", temperatures.get(2).unwrap_or(&-1));
}
```

Predice antes de ejecutar: ¿qué llamada devuelve la reserva? ¿Qué pasa si tienes un dato presente igual a la reserva?

Comprueba la salida del ejemplo.

```text
8
-1
```

## Distingue lectura de conversión

**Result**. Tipo que distingue éxito de error. `Ok(7)` contiene 7 y `Err(error)` contiene el fallo.

**Búfer**. Lugar donde guardas el texto a medida que llega. Un `String` vacío sirve de búfer para `read_line`.

`read_line(&mut line)` agrega texto al búfer, incluido el salto si lo leyó. Devuelve `std::io::Result<usize>`. `Ok(n)` indica cuántos bytes se añadieron y `Ok(0)` indica fin de entrada. Una línea vacía terminada por un salto añade al menos un byte. `Err(error)` señala un fallo de lectura. Una lectura correcta puede traer letras donde esperabas un número. Tras `trim()`, `parse::<i32>()` entrega otro `Result` porque el formato o el tamaño pueden ser inválidos. `unwrap()` provoca un pánico si recibe un error. `unwrap_or` permite continuar con una reserva. Escribe ` 17 ` en la mesa y luego prueba con `x`.

```rust run
fn main() {
    let mut line = String::new();
    match std::io::stdin().read_line(&mut line) {
        Ok(0) => println!("EOF"),
        Ok(_) => println!("{}", line.trim().parse::<i32>().unwrap_or(-1)),
        Err(_) => println!("ERR"),
    }
}
```

Predice antes de ejecutar: ¿qué imprime con espacios alrededor de 17? ¿Qué imprime con x?

Comprueba la salida del ejemplo.

```text
17
```

## Devuelve el error con ?

**Propagar**. Entregar un error al código que llamó a la función. El operador `?` puede hacerlo automáticamente.

Dentro de una función que devuelve un `Result` compatible, `?` extrae el dato de `Ok` y deja avanzar el cálculo. Ante `Err`, devuelve el error de inmediato a quien llamó. Declara `Result<i32, ParseIntError>` para distinguir el valor correcto del error de conversión. Incluye `Ok(...)` en la ruta exitosa. Quien llama puede usar `match` para decidir qué hacer en vez de elegir la respuesta dentro de la función que convierte.

```rust run
use std::num::ParseIntError;

fn compare(text: &str) -> Result<bool, ParseIntError> {
    let number: i32 = text.trim().parse()?;
    Ok(number > 5)
}

fn main() {
    for text in [" 7 ", "?", "4"] {
        match compare(text) {
            Ok(above) => println!("{}", above),
            Err(_) => println!("ERR"),
        }
    }
}
```

Predice antes de ejecutar: ¿cuáles llamadas llegan a la comparación? ¿En cuál sale el error temprano?

Comprueba la salida del ejemplo.

```text
true
ERR
false
```

## Lee hasta el fin de entrada

`stdin().lines()` entrega un iterador de resultados, uno por línea. Quita los terminadores de línea y conserva los espacios restantes. Puedes usar `for` si quieres recorrerlo completo. Si necesitas separar una cabecera, llama a `next()` en un iterador mutable. Devuelve `Some(Ok(texto))` para una línea correcta, `Some(Err(error))` para un fallo de lectura y `None` cuando se acaba. Un `while let Some(line) = lines.next()` permite leer más de un valor dentro de la misma vuelta. Para este ejemplo, escribe `8` y `oops` en líneas separadas.

```rust run
fn main() {
    for line in std::io::stdin().lines() {
        match line {
            Ok(text) => match text.trim().parse::<i32>() {
                Ok(number) => println!("{}", number),
                Err(_) => println!("ERR"),
            },
            Err(_) => break,
        }
    }
}
```

Predice antes de ejecutar: ¿qué sale para cada línea? ¿Qué verás si agregas una línea vacía en medio?

Comprueba la salida del ejemplo.

```text
8
ERR
```

## Errores típicos

Con `"7".parse()?` dentro de un `main` que devuelve `()`, Rust no tiene cómo devolver el error. Usa `?` dentro de una función que devuelva el `Result` y maneja ese resultado en `main`. El mensaje se ve así.

```text
error[E0277]: the `?` operator can only be used in a function that returns `Result` or `Option` (or another type that implements `FromResidual`)
```

- Un salto sin quitar puede provocar un error de conversión. Usa `trim()` si los espacios exteriores no forman parte del dato.
- Al repetir `read_line` sobre el mismo `String`, llama a `clear()` si sólo quieres conservar la última línea.

## Para practicar

- Lee un entero y usa 20 como valor de reserva si la conversión falla.
- Usa `lines()` para contar cuántas líneas se convierten bien y cuántas fallan.

## Palabras nuevas

- **Option**. Tipo para un valor presente o ausente.
- **Result**. Tipo que distingue éxito de error.
- **Búfer**. Lugar donde guardas el texto a medida que llega.
- **Propagar**. Entregar un error al código que llamó a la función.
