<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# HashMap y conteo

**Mapa**. Colección que asocia cada clave con su valor. Puedes asociar el puesto 3 con 12 unidades.

Si llegan datos de varios puestos de un mercado en cualquier orden, puedes guardar un total por puesto. Un HashMap relaciona cada clave con su valor y permite actualizar un total sin buscar a mano entre todas las parejas.

## Busca por clave

**Importar**. Traer un nombre para usarlo en el código. `use std::collections::HashMap;` trae el nombre `HashMap`.

Importa `std::collections::HashMap`. En un mapa, cada clave es única y da acceso a un valor. Todas las claves tienen el mismo tipo y todos los valores tienen otro tipo común, que también puede coincidir con el de las claves. `insert` agrega una pareja o reemplaza el valor si la clave ya existe. `get` presta el valor mediante un `Option`. `len()` cuenta claves distintas, aunque una de ellas se haya actualizado muchas veces.

```rust run
use std::collections::HashMap;

fn main() {
    let mut stock = HashMap::new();
    stock.insert(7, 3);
    stock.insert(7, 5);
    println!("{}", stock.get(&7).unwrap_or(&0));
    println!("{}", stock.get(&9).unwrap_or(&0));
    println!("{}", stock.len());
}
```

Predice antes de ejecutar: ¿cuántas claves hay? ¿Qué valor conserva la clave 7?

Comprueba la salida del ejemplo.

```text
5
0
1
```

## Acumula con entry

**Entrada del mapa**. Lugar asociado a una clave, que puede estar ocupado o vacío. `entry(3)` permite comprobarlo y actualizar el valor.

Para contar, localiza la entrada con `entry(key)`. Al encadenar `or_insert(0)`, obtienes una referencia mutable al valor existente o al cero recién insertado. El asterisco de `*total` accede al entero detrás de esa referencia para actualizarlo en el mapa. Puedes usar la misma operación dentro de un bucle sin distinguir a mano entre la primera visita y las siguientes. Cambia el cero sólo si el valor inicial que exige tu problema es otro.

```rust run
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for code in [3, 2, 3, 3] {
        let total = counts.entry(code).or_insert(0);
        *total += 1;
    }
    println!("{}", counts.get(&3).unwrap_or(&0));
}
```

Predice antes de ejecutar: ¿cuándo se inserta el cero para la clave 3? ¿Qué valor termina en el mapa?

Comprueba la salida del ejemplo.

```text
3
```

## Recorre las parejas y ordena

El recorrido de un HashMap da parejas, pero su orden no está garantizado. Si vas a usar el mapa después, `iter()` presta sus claves y valores. Cuando ya terminaste de acumular, `into_iter()` toma el mapa y entrega parejas propias. Usa `collect()` para reunirlas en un `Vec<_>`; el guion bajo permite inferir el tipo de cada pareja. `sort()` ordena las parejas por su primer campo y usa el segundo en empate. Como las claves son únicas, basta con que la clave ocupe el primer campo. Así el informe sale igual en cada ejecución.

```rust run
use std::collections::HashMap;

fn main() {
    let mut counts = HashMap::new();
    for code in [10, 2, 10] {
        *counts.entry(code).or_insert(0) += 1;
    }
    let mut rows: Vec<_> = counts.into_iter().collect();
    rows.sort();
    for (code, count) in rows {
        println!("{} {}", code, count);
    }
}
```

Predice antes de ejecutar: ¿va primero 2 o 10? ¿Qué orden tendrías si trataras las claves como texto?

Comprueba la salida del ejemplo.

```text
2 1
10 2
```

## Errores típicos

Si el mapa contiene solo la clave `1`, acceder con `counts[&2]` detiene el programa. Usa `counts.get(&2)` y decide qué hacer con `None`. El mensaje se ve así.

```text
no entry found for key
```

- Llamar a `insert(key, 1)` en cada vuelta reemplaza el contador anterior. Busca la misma entrada y aumenta su valor.
- Ordenar los números convertidos a texto pone `10` antes que `2`. Ordena las claves con el tipo que pide el formato.
- Imprimir mientras recorres el mapa puede parecer correcto una vez por casualidad. Ordena las parejas antes de imprimir.

## Para practicar

- Cuenta las apariciones de tres códigos de una plantilla y comprueba qué pasa con un código ausente.
- Acumula ajustes positivos y negativos por número de caja y ordena las filas por caja.

## Palabras nuevas

- **Mapa**. Colección que asocia cada clave con su valor.
- **Importar**. Traer un nombre para usarlo en el código.
- **Entrada del mapa**. Lugar asociado a una clave, que puede estar ocupado o vacío.
