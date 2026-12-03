<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Propiedad y movimientos

**Propiedad**. Regla que indica quién guarda cada valor. Tras mover un `String`, el nuevo dueño puede usarlo.

Si editas una etiqueta de texto, a veces quieres conservar también el original. La propiedad te permite ver qué nombre conserva el texto, quién puede recibirlo y cuándo necesitas otra copia.

## Separa String de &str

**Literal**. Valor escrito directamente en el código. `"A"` es un literal de texto.

**Byte**. Grupo de ocho bits. En ASCII, la letra A ocupa un byte.

Un literal como `"A"` es un `&str`, una vista de texto. Puedes usarlo directamente para imprimir una etiqueta fija. Para construir un texto propio que pueda crecer, crea un `String` con `String::from` o empieza vacío con `String::new`. Si el nombre es mutable, `push_str` agrega texto al final. Puedes pasar un literal a ese método. `len()` mide bytes, que coinciden con los caracteres en ASCII. En la próxima unidad verás con más detalle qué significa que un texto sea una vista.

```rust run
fn main() {
    let code: &str = "A";
    let mut label = String::from(code);
    label.push_str("2");
    println!("{}", code);
    println!("{} {}", label, label.len());
}
```

Predice antes de ejecutar: ¿qué texto cambia al añadir 2? ¿Qué longitud se imprime?

Comprueba la salida del ejemplo.

```text
A
A2 2
```

## Sigue el movimiento

**Movimiento**. Paso de propiedad de un valor a otro nombre o a una función. `let copy = label;` mueve un `String`.

Un `String` posee su almacenamiento. Al asignarlo a otro nombre, Rust transfiere la propiedad y deja de permitir el acceso por el nombre anterior. Pasar un `String` a un parámetro de tipo `String` hace lo mismo. Si la función devuelve el valor, quien la llama puede recibirlo en otro nombre. Los tipos simples como `i32` implementan `Copy`. Cuando asignas un `i32` a otro nombre, los dos se pueden seguir usando. Imprimir un `String` con el formato de `println!` sólo lo toma prestado, así que puedes imprimirlo de nuevo.

```rust run
fn mark(mut label: String) -> String {
    label.push_str("!");
    label
}

fn main() {
    let label = String::from("A");
    let marked = mark(label);
    println!("{}", marked);
    println!("{}", marked);
}
```

Predice antes de ejecutar: ¿qué nombre contiene el resultado devuelto por la función? ¿Podrías imprimir label después de llamar a mark?

Comprueba la salida del ejemplo.

```text
A!
A!
```

## Clona cuando necesites los dos textos

Llama a `clone()` para crear un segundo `String` con los mismos bytes. Cada uno tiene su propio almacenamiento. Si añades una marca a la copia, el original conserva su contenido. Copiar un texto cuesta espacio y tiempo, así que piensa si las dos versiones se van a usar. Para un texto leído con la receta de stdin, ya tienes un `String` en `line`. Si quieres guardar el texto sin el salto final, `line.trim().to_string()` quita el espacio de los extremos y crea un `String` propio del resultado.

```rust run
fn main() {
    let original = String::from("B");
    let mut copy = original.clone();
    copy.push_str("2");
    println!("{}", original);
    println!("{}", copy);
}
```

Predice antes de ejecutar: ¿cuál de los dos textos incluye 2? ¿Qué pasaría con el nombre original si cambiaras la clonación por una asignación directa?

Comprueba la salida del ejemplo.

```text
B
B2
```

## Errores típicos

Si haces `let owned = label;`, el `String` pasa a `owned`. Si luego intentas imprimir `label`, Rust señala que el valor se movió. Usa `owned` o clona el texto antes si necesitas ambos. El mensaje se ve así.

```text
error[E0382]: borrow of moved value: `label`
```

- Pasar un literal a un parámetro `String` produce E0308, `mismatched types`. El literal tiene tipo `&str`.
- Una copia que se hace después de editar el texto conserva el texto ya editado. Decide en qué punto necesitas guardar la versión anterior.

## Para practicar

- Crea una función que reciba una etiqueta propia, agregue un punto y la devuelva para imprimirla.
- Clona una etiqueta con dos letras y construye dos versiones con sufijos distintos. Muestra primero la original.

## Palabras nuevas

- **Propiedad**. Regla que indica quién guarda cada valor.
- **Literal**. Valor escrito directamente en el código.
- **Byte**. Grupo de ocho bits.
- **Movimiento**. Paso de propiedad de un valor a otro nombre o a una función.
