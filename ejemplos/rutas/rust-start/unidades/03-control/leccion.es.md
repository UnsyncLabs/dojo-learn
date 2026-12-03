<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Condicionales y bucles

Una tienda puede aplicar una regla de precio y un marcador puede contar rondas con el mismo conjunto de instrucciones. En esta unidad eliges qué hacer y controlas cuántas veces se hace.

## Elige un valor con if

**Bloque**. Grupo de instrucciones entre llaves. El bloque tras un `if` solo se ejecuta si la condición es verdadera.

Una condición (como `minutes <= 30`) produce un `bool`. Con `if`, Rust ejecuta el bloque si la condición es verdadera. Puedes comprobar otra condición con `else if` y atender el resto de los casos con `else`. Cuando guardas el resultado de un `if`, cada rama debe producir el mismo tipo. El valor sale de la última expresión de la rama, escrita sin punto y coma. Si el límite forma parte de la oferta, inclúyelo en la comparación.

```rust run
fn main() {
    let minutes = 30;
    let price = if minutes <= 30 { 2 } else { 5 };
    println!("{}", price);
}
```

Predice antes de ejecutar: ¿cuánto cuesta justo en 30? ¿Qué cuesta si cambias a 31?

Comprueba la salida del ejemplo.

```text
2
```

## Repite hasta una condición

**Condición de parada**. Regla que determina cuándo salir. Puedes hacer `break` cuando el contador llega a cero.

Usa `while` cuando puedas comprobar antes de cada vuelta si queda algo por hacer. Si la condición empieza siendo falsa, el cuerpo se ejecuta cero veces. Un `loop` entra siempre e inicia otra vuelta al acabar el cuerpo. Coloca un `break` para salir cuando alcances la condición de parada. En ambos casos, identifica qué va a cambiar en cada vuelta. Un contador que nunca cambia puede dejar el programa repitiendo para siempre.

```rust run
fn main() {
    let mut remaining = 3;
    while remaining > 0 {
        println!("{}", remaining);
        remaining = remaining - 1;
    }
    loop {
        if remaining == 2 {
            break;
        }
        remaining = remaining + 1;
    }
    println!("{}", remaining);
}
```

Predice antes de ejecutar: ¿se imprime el cero al contar hacia atrás? ¿Cuánto vale el contador cuando sale del segundo bucle?

Comprueba la salida del ejemplo.

```text
3
2
1
2
```

## Recorre y acumula con for

**Rango**. Secuencia con límites. `1..4` recorre 1, 2 y 3.

Con `for` y un rango sabes de dónde vienen los valores de cada vuelta. `1..4` recorre 1, 2 y 3. Para incluir el límite final, escribe `1..=4`. Si el inicio supera el final de estos rangos, no hay vueltas. Puedes declarar un acumulador mutable fuera del bucle para conservar un total. En cada vuelta, el acumulador parte del valor que dejó la vuelta anterior. Usa la receta de la unidad 2 si los límites vienen de la entrada.

```rust run
fn main() {
    let mut total = 0;
    for step in 1..=4 {
        total = total + step;
    }
    println!("{}", total);
}
```

Predice antes de ejecutar: ¿cuánto sumas con el extremo incluido? ¿Qué resultado da el rango sin el signo igual?

Comprueba la salida del ejemplo.

```text
10
```

## Errores típicos

En `if true { 5 } else { "free" }`, una rama da un entero y la otra da texto. Si guardas un precio entero, cambia la segunda rama a `0`. El mensaje se ve así.

```text
error[E0308]: `if` and `else` have incompatible types
```

- Si usas `=` donde quieres comparar, escribes una asignación. Para comprobar igualdad usa `==`.
- Para contar hasta un límite incluido, comprueba el último valor del rango. Con `..` ese valor no entra.

## Para practicar

- Muestra un código distinto para una puntuación menor que 10, igual a 10 o mayor que 10.
- Lee un entero entre 0 y 20 y suma los números pares positivos hasta ese límite, incluido si es par.

## Palabras nuevas

- **Bloque**. Grupo de instrucciones entre llaves.
- **Condición de parada**. Regla que determina cuándo salir.
- **Rango**. Secuencia con límites.
