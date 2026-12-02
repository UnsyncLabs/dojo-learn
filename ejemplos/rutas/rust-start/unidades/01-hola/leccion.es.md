<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Tu primer programa

Un programa que escribe algo en la consola te deja comprobar exactamente qué trabajo hizo. Aquí vas a construir salidas pequeñas que puedas leer a simple vista, como un cartel de andén o las filas de un plano.

## Arranca en main

Rust empieza a ejecutar un programa de consola en la función `main`. Por ahora, lee `fn main()` como la cabecera que marca el comienzo. Las llaves encierran el cuerpo, y el contenido se lee de arriba abajo. Cada llamada que escribe una línea termina con punto y coma. La sangría de cuatro espacios te ayuda a ver qué está dentro del cuerpo cuando añades más instrucciones. Las comillas dobles delimitan el texto en el código. La consola muestra su contenido sin esas comillas.

```rust run
fn main() {
    println!("A");
    println!("B");
}
```

Predice antes de ejecutar: ¿cuántas líneas aparecerán? ¿Qué cambia si intercambias las dos llamadas?

## Rellena huecos en el mensaje

El signo de exclamación de `println!` indica que es una macro. Puedes empezar usándola como una instrucción para mostrar una línea. El texto entre comillas puede tener huecos escritos como `{}`. Después de ese texto, añade un argumento por hueco, separado por comas. Rust usa el primero para el primer hueco y sigue el mismo orden para los demás. Los espacios dentro de las comillas forman parte del mensaje. Para escribir una llave literal dentro del formato, duplícala, como en `{{}}`.

```rust run
fn main() {
    println!("{}:{}", "A", 4);
    println!("{{{}}}", "B");
}
```

Predice antes de ejecutar: ¿qué caracteres rodearán a B? ¿Habrá espacios alrededor de los dos puntos?

## Distingue comentarios y saltos

Fuera de las comillas, `//` convierte el resto de la línea en un comentario. Úsalo para dejar una nota breve sobre la intención del código. `println!` añade un salto al final de su mensaje. Si también escribes `\n` dentro de las comillas, ese salto va en medio del mensaje. Una llamada vacía `println!()` escribe un solo salto. Después de una línea que ya terminó, esa llamada deja una línea vacía visible antes del siguiente texto.

```rust run
fn main() {
    // Header and separator
    println!("A");
    println!();
    println!("B\nC");
}
```

Predice antes de ejecutar: ¿entre qué letras quedará una línea vacía? ¿En qué línea aparecerá C?

## Errores típicos

- Con `println("A")` aparece E0423, “cannot find function `println` in this scope”. Revisa el signo de exclamación.
- Dos huecos y un argumento producen `2 positional arguments in format string, but there is 1 argument`. Cuenta los huecos de izquierda a derecha.
- Los espacios dentro de las comillas se imprimen. Compara `A:B` con `A: B` cuando la salida debe coincidir con un formato.

## Para practicar

- Haz un cartel con dos códigos separados por una línea vacía. Cuenta los saltos antes de ejecutarlo.
- Muestra dos números entre llaves, uno por línea, y añade un comentario que explique qué se está contando.
