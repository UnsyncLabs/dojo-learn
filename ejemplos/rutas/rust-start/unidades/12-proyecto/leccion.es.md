<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Proyecto de resumen de texto

Construye un informe que diga cuántas líneas y palabras contiene un texto y qué palabras se repiten más. Prueba las piezas por separado para ubicar un fallo antes de juntar el informe.

## Separa la cabecera del texto

**Encabezado**. Primera línea con una instrucción para el informe. `2` pide mostrar hasta dos palabras distintas.

El informe empieza con una decisión: cuántas palabras mostrar. Lee ese N con `next()` antes del bucle y conviértelo a `usize`, el tipo para cantidades e índices. En este proyecto la cabecera está garantizada y el texto puede estar vacío. Cuenta las líneas que quedan después de leerla. Una línea vacía también es una línea. En la mesa escribe `2` y luego `mint`, cada uno en su línea. También puedes probar una entrada con sólo la cabecera.

```rust run
fn main() {
    let mut lines = std::io::stdin().lines();
    let limit: usize = lines.next().unwrap().unwrap().trim().parse().unwrap();
    let mut count = 0;
    for line in lines {
        let _text = line.unwrap();
        count += 1;
    }
    println!("{} {}", limit, count);
}
```

Predice antes de ejecutar: ¿qué número es el límite y cuál es la cantidad de líneas? ¿Qué pasa si sólo escribes 2?

Comprueba la salida del ejemplo.

```text
2 1
```

## Cuenta palabras en cada línea

**Ocurrencia**. Cada vez que aparece una palabra. `mint mint` contiene dos ocurrencias de `mint`.

Aquí una palabra es un tramo entre espacios en blanco. `split_whitespace()` separa palabras aunque haya varios espacios o una tabulación y no produce palabras vacías. Cuenta las líneas en el bucle exterior y las palabras en el bucle interior. Si primero quieres comprobar el total de palabras de una sola línea, llama a `count()` sobre su iterador. Conserva mayúsculas y puntuación como parte de cada palabra cuando aparezcan en texto libre. Los retos con ranking usan palabras ASCII minúsculas para fijar el orden alfabético.

```rust run
fn main() {
    let lines = ["mint  basil", "", "basil\tsage"];
    for line in lines {
        println!("{}", line.split_whitespace().count());
    }
}
```

Predice antes de ejecutar: ¿qué aporta la línea vacía? ¿Cuántas palabras hay en total?

Comprueba la salida del ejemplo.

```text
2
0
2
```

## Conserva las frecuencias

**Frecuencia**. Número de ocurrencias de una palabra. En `mint moss mint`, la frecuencia de `mint` es 2.

Añade un seguimiento por palabra al mismo bucle que cuenta apariciones. Cada `&str` que sale de `split_whitespace()` está prestado de la línea actual. Si quieres conservar la clave en el mapa después de que termine esa vuelta, crea un `String` con `to_string()`. Incrementa la entrada de esa palabra cada vez que aparezca. Al probar esta pieza, comprueba que una palabra repetida en dos líneas aumenta el mismo contador.

```rust run
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for text in ["mint sage", "mint"] {
        let line = String::from(text);
        for word in line.split_whitespace() {
            *counts.entry(word.to_string()).or_insert(0) += 1;
        }
    }
    println!("{}", counts.get("mint").unwrap_or(&0));
}
```

Predice antes de ejecutar: ¿cuántas veces se actualiza la entrada de mint? ¿Cuántas claves quedan al final?

Comprueba la salida del ejemplo.

```text
2
```

## Ordena y corta el informe

**Desempate**. Regla que decide el orden cuando dos conteos son iguales. Aquí gana la palabra que va antes alfabéticamente.

Pasa las parejas a un vector para ordenarlas con `sort_by`, que usa una clausura para decidir el orden de dos filas. `cmp` devuelve cuál de sus dos valores va primero. Comparar el segundo contador con el primero pone los grandes delante. Con `then_with` comparas las palabras sólo si los contadores empatan. Usa `take(N)` después de ordenar para quedarte con las primeras filas disponibles. Al juntar todo, imprime primero los totales y después el ranking.

```rust run
fn main() {
    let mut rows = vec![("sage", 2), ("mint", 3), ("basil", 2)];
    rows.sort_by(|(word_a, count_a), (word_b, count_b)| {
        count_b.cmp(count_a).then_with(|| word_a.cmp(word_b))
    });
    for (word, count) in rows.into_iter().take(2) {
        println!("{} {}", word, count);
    }
}
```

Predice antes de ejecutar: ¿qué palabra gana el empate para el segundo lugar? ¿Qué sale si el límite baja a cero?

Comprueba la salida del ejemplo.

```text
mint 3
basil 2
```

## Errores típicos

Si el encabezado es `two`, convertirlo a `usize` da `Err`. Llamar a `unwrap()` sobre ese error detiene el programa. En el reto, el encabezado es un entero válido. Para probar a mano, usa un número como `2`. El mensaje se ve así.

```text
called `Result::unwrap()` on an `Err` value: ParseIntError { kind: InvalidDigit }
```

- Contar la cabecera como texto añade una línea y puede añadir una palabra que nunca estuvo en el mensaje. Léela antes del bucle.
- Ordenar sólo por frecuencia deja el orden de los empates a merced del recorrido del mapa. Compara las palabras en empate.
- Aplicar el límite antes de ordenar descarta candidatos por el orden del mapa. Recorta el vector cuando el ranking esté listo.

## Para practicar

- Prueba un texto vacío, uno con una sola línea en blanco y uno con una palabra repetida.
- Cambia el límite para que dos palabras empaten en el último puesto que se imprime.

## Palabras nuevas

- **Encabezado**. Primera línea con una instrucción para el informe.
- **Ocurrencia**. Cada vez que aparece una palabra.
- **Frecuencia**. Número de ocurrencias de una palabra.
- **Desempate**. Regla que decide el orden cuando dos conteos son iguales.
