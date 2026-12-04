<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Structs y métodos

**Estructura**. Tipo que agrupa datos con nombre. Una reserva junta noches y precio por noche.

Una reserva tiene varios datos que conviene mantener juntos. Un struct les pone nombre y sus métodos reúnen los cálculos que usan esos datos.

## Dale un nombre a cada campo

**Campo**. Cada dato con nombre de una estructura. `booking.nights` lee el campo de noches.

Declara un tipo con `struct` y escribe el nombre y el tipo de cada campo. Luego construye un valor del tipo entre llaves, dando un valor para cada campo. El orden de los campos en el literal puede cambiar porque el nombre aclara cuál se llena. Usa un punto para acceder a uno. Los nombres de tipos suelen usar mayúscula inicial, como `Booking`. Sus campos siguen la convención de las variables, como `nightly_rate`.

```rust run
struct Booking {
    nights: i32,
    nightly_rate: i32,
}

fn main() {
    let booking = Booking { nightly_rate: 7, nights: 3 };
    println!("{} {}", booking.nights, booking.nightly_rate);
}
```

Predice antes de ejecutar: ¿en qué orden aparecen los datos y qué determina ese orden?

Comprueba la salida del ejemplo.

```text
3 7
```

## Presta el valor a un método

**Método**. Función que llamas sobre un valor usando un punto, como `booking.total()`.

Un bloque `impl Booking` añade operaciones al tipo. Un método cuyo primer parámetro es `&self` recibe un préstamo compartido de la reserva en que lo llamas. Por eso puede leer sus campos mediante `self` y quien llama puede seguir usando la reserva. El punto en `booking.total()` elige el valor que presta `self`. Otros parámetros, si los hay, se escriben dentro de los paréntesis al llamar.

```rust run
struct Booking {
    nights: i32,
    nightly_rate: i32,
}

impl Booking {
    fn total(&self) -> i32 {
        self.nights * self.nightly_rate
    }
}

fn main() {
    let booking = Booking { nights: 3, nightly_rate: 7 };
    println!("{} {}", booking.total(), booking.nights);
}
```

Predice antes de ejecutar: ¿qué total imprime? ¿Cuántas noches quedan guardadas después de la llamada?

Comprueba la salida del ejemplo.

```text
21 3
```

## Construye y luego modifica

**Constructor**. Función que crea un valor del tipo. `Counter::new()` prepara un contador.

Una función asociada sin receptor se llama con el nombre del tipo y `::`. Un constructor es una función asociada que crea una instancia. Suele llamarse `new` y puede usar `Self` para referirse al tipo del bloque `impl`. Si un nombre de parámetro coincide con el campo, puedes escribirlo una sola vez en el literal. Un método con `&mut self` puede cambiar la instancia después; para llamarlo, declara mutable la variable que posee el valor.

```rust run
struct Counter {
    count: i32,
}

impl Counter {
    fn new(count: i32) -> Self {
        Self { count }
    }

    fn add(&mut self, amount: i32) {
        self.count += amount;
    }
}

fn main() {
    let mut counter = Counter::new(2);
    counter.add(3);
    counter.add(1);
    println!("{}", counter.count);
}
```

Predice antes de ejecutar: ¿qué valor se guarda al construir el contador? ¿Qué cambia tras cada llamada?

Comprueba la salida del ejemplo.

```text
6
```

## Errores típicos

`Booking { nights: 2 }` deja fuera el precio por noche que pertenece a la estructura. Añade `nightly_rate` con su valor al crear la reserva. El mensaje se ve así.

```text
error[E0063]: missing field `nightly_rate` in initializer of `Booking`
```

- Para modificar un campo desde un método, usa un préstamo mutable. Con `&self` puedes obtener E0594, `cannot assign to`.
- Llama a un constructor con `Tipo::new(...)`. El punto busca un método sobre un valor que ya existe.

## Para practicar

- Modela el ancho y alto de un marco y calcula su perímetro con un método.
- Crea un contador que arranque en cero y reste siempre que retires una ficha.

## Palabras nuevas

- **Estructura**. Tipo que agrupa datos con nombre.
- **Campo**. Cada dato con nombre de una estructura.
- **Método**. Función que llamas sobre un valor usando un punto, como `booking.total()`.
- **Constructor**. Función que crea un valor del tipo.
