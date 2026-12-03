<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Préstamos y slices

**Préstamo**. Uso temporal de un valor que sigue perteneciendo a otro nombre. `&label` permite leer la etiqueta.

Un préstamo deja que una función trabaje con datos que pertenecen a otro nombre. Esto sirve para medir una etiqueta, ajustarla en su sitio o examinar un tramo de mediciones sin copiar toda la colección.

## Lee con una referencia compartida

Escribe `&label` para crear una referencia compartida al valor. Puedes pasarla a un parámetro que acepte una referencia, como `&String`. El dueño conserva el valor. Puedes tener varias referencias compartidas al mismo dato a la vez y usarlas para leerlo. Para texto de sólo lectura suele convenir `&str`, que acepta un literal o una vista de un `String`. En una llamada que pide `&str`, puedes pasar `&label` y Rust adapta la referencia.

```rust run
fn size(text: &str) -> usize {
    text.len()
}

fn main() {
    let label = String::from("MAP");
    println!("{}", size(&label));
    println!("{}", size("A"));
    println!("{}", label);
}
```

Predice antes de ejecutar: ¿qué longitudes salen? ¿Puedes volver a usar label después de llamar a size?

Comprueba la salida del ejemplo.

```text
3
1
MAP
```

## Modifica con un préstamo exclusivo

**Referencia mutable**. Permiso temporal para cambiar el valor. Con `&mut label` puedes añadir texto a la etiqueta.

Para que una función pueda modificar un `String`, declara el parámetro `&mut String` y pásale `&mut label`. El nombre dueño también debe ser mutable. Mientras el préstamo mutable está en uso, no puede haber otro préstamo simultáneo al mismo valor, ni compartido ni mutable. Una referencia puede dejar de estar en uso tras su última lectura, aunque su nombre siga dentro del bloque. En una llamada corta que no devuelve referencias, puedes volver a usar el dueño después de la llamada.

```rust run
fn stamp(label: &mut String) {
    label.push_str("!");
}

fn main() {
    let mut label = String::from("A");
    let preview = &label;
    println!("{}", preview);
    stamp(&mut label);
    println!("{}", label);
}
```

Predice antes de ejecutar: ¿cuál es la primera versión impresa? ¿Qué préstamo estaría todavía activo si movieras la impresión de preview al final?

Comprueba la salida del ejemplo.

```text
A
A!
```

## Recorta texto o un arreglo

**Corte**. Vista prestada de un tramo seguido. `&readings[1..3]` muestra los elementos de índices 1 y 2.

**UTF-8**. Forma de guardar texto en bytes. `A` ocupa un byte y `é` ocupa dos.

Un slice es una vista prestada de un tramo contiguo. Un arreglo como `[4, 9, 2]` guarda tres valores del mismo tipo. Sus índices empiezan en cero. El rango de `&readings[1..3]` incluye 1 y excluye 3. El slice resultante, de tipo `&[i32]`, también empieza en índice cero y puede pasarse a una función sin copiar sus elementos. `usize` es el tipo entero que usan las longitudes y los índices. En texto el resultado es `&str` y el rango cuenta bytes. Con ASCII, cada carácter ocupa un byte. Para texto UTF-8 más general, los extremos deben coincidir con límites entre caracteres.

```rust run
fn main() {
    let readings = [4, 9, 2];
    let window: &[i32] = &readings[1..3];
    let code = "AB12";
    let prefix = &code[0..2];
    println!("{} {}", window[0], window.len());
    println!("{}", prefix);
}
```

Predice antes de ejecutar: ¿qué valor tiene el índice cero del slice? ¿Cuántas letras se imprimen del código?

Comprueba la salida del ejemplo.

```text
9 2
AB
```

## Errores típicos

Si `preview` aún necesita leer `&label`, Rust rechaza un préstamo mutable a la vez. Muestra `preview` antes de tomar `&mut label` y luego edita la etiqueta. El mensaje se ve así.

```text
error[E0502]: cannot borrow `label` as mutable because it is also borrowed as immutable
```

- Dos préstamos mutables activos provocan E0499, “cannot borrow `label` as mutable more than once at a time”. Completa el trabajo con el primero antes de pedir otro.
- Un rango fuera del arreglo puede fallar al ejecutar. En texto también puede fallar un extremo que corte un carácter UTF-8.

## Para practicar

- Recorta el sufijo de dos bytes de un código ASCII y pásalo a una función que informe su longitud.
- Toma dos ventanas distintas de un arreglo de cinco medidas y calcula sus sumas con la misma función.

## Palabras nuevas

- **Préstamo**. Uso temporal de un valor que sigue perteneciendo a otro nombre.
- **Referencia mutable**. Permiso temporal para cambiar el valor.
- **Corte**. Vista prestada de un tramo seguido.
- **UTF-8**. Forma de guardar texto en bytes.
