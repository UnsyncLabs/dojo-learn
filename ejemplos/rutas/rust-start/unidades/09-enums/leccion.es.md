<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Enums y match

El estado de una entrega puede ser pendiente, en camino o recibida. Un enum reúne alternativas así en un tipo y te permite expresar qué hacer con cada una.

## Nombra las alternativas

Declara un `enum` y escribe las variantes entre llaves. Para crear un valor, elige una sola variante mediante el nombre del tipo y `::`. En un `match`, cada brazo tiene un patrón a la izquierda de `=>` y una expresión a la derecha. Rust prueba los patrones de arriba abajo y usa el primer brazo que encaja. Como `match` es una expresión, puedes guardar el resultado si todos los brazos devuelven el mismo tipo.

```rust run
enum Signal {
    Stop,
    Go,
}

fn main() {
    for signal in [Signal::Go, Signal::Stop] {
        let label = match signal {
            Signal::Stop => "0",
            Signal::Go => "1",
        };
        println!("{}", label);
    }
}
```

Predice antes de ejecutar: ¿qué brazo coincide en la primera vuelta? ¿Qué dos textos imprime el programa?

## Guarda datos en algunas variantes

Una variante puede contener valores. Escribe sus tipos entre paréntesis y pon los valores entre paréntesis al construirla. Cuando el patrón coincide, puedes darle un nombre al dato de dentro para usarlo en ese brazo. Un `match` tiene que cubrir todas las posibilidades. El patrón `_` acepta cualquiera que quede, pero si enumeras las variantes, el compilador te recordará que añadas un brazo cuando amplíes el tipo. Así puedes asignar una regla distinta a cada alternativa.

```rust run
enum Coupon {
    None,
    Fixed(i32),
    Double(i32),
}

fn discount(coupon: Coupon) -> i32 {
    match coupon {
        Coupon::None => 0,
        Coupon::Fixed(value) => value,
        Coupon::Double(value) => value * 2,
    }
}

fn main() {
    println!("{}", discount(Coupon::None));
    println!("{}", discount(Coupon::Fixed(3)));
    println!("{}", discount(Coupon::Double(3)));
}
```

Predice antes de ejecutar: ¿qué resultado cambia respecto al dato guardado? ¿Qué devuelve la variante sin datos?

## Extrae una sola variante con if let

Usa `if let` cuando te interesa ejecutar un bloque sólo si encaja un patrón. A la izquierda va el patrón y a la derecha del signo igual va el valor examinado. El nombre del dato vive dentro del bloque. Puedes añadir `else` si necesitas hacer lo mismo para todos los demás casos. En un vector, cada elemento tiene el mismo tipo enum y puede guardar una variante diferente.

```rust run
enum Round {
    Bonus(i32),
    Empty,
}

fn main() {
    let rounds = vec![Round::Bonus(4), Round::Empty, Round::Bonus(3)];
    let mut total = 0;
    for round in rounds {
        if let Round::Bonus(value) = round {
            total += value;
        }
    }
    println!("{}", total);
}
```

Predice antes de ejecutar: ¿cuántas veces se ejecuta el bloque? ¿Con qué valor termina el acumulador?

## Errores típicos

- Si un `match` omite casos, Rust da E0004, `non-exhaustive patterns`. Comprueba todas las variantes.
- Usar el dato de una variante fuera de su brazo o bloque puede causar E0425, `cannot find value`. Su nombre sólo está disponible donde el patrón encaja.
- Colocar `_` primero tapa los patrones siguientes. Pon el patrón general al final.

## Para practicar

- Representa un envío en espera y otro en camino que guarda kilómetros restantes.
- Suma los metros de avance de una ruta e ignora las variantes que representan paradas.
