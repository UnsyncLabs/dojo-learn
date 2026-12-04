<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol) -->

# Vectores e iteradores

**Vector**. Colección ordenada que puede crecer. `vec![3, 4]` empieza con dos enteros.

Un arreglo tiene una longitud fija. Cuando la cantidad de datos depende de lo que leas, un vector te deja empezar con lo que tienes y añadir datos después.

## Construye una colección que crece

Un `Vec<i32>` guarda enteros del mismo tipo en el orden en que entraron. Puedes empezar vacío con `Vec::new()` o enumerar valores iniciales con `vec![...]`. Declara el vector con `mut` para usar `push`, que añade un elemento al final. Igual que con un arreglo, los índices empiezan en cero. Puedes prestar un tramo con un slice para compartir sólo una parte de la colección.

```rust run
fn main() {
    let mut weights = vec![4, 9];
    weights.push(2);
    let tail = &weights[1..];
    println!("{} {}", weights.len(), tail[0]);
}
```

Predice antes de ejecutar: ¿qué se añade al vector? ¿Qué elemento quedó primero en el slice?

Comprueba la salida del ejemplo.

```text
3 9
```

## Transforma y acumula

**Iterador**. Valor que entrega elementos uno por uno. `scores.iter()` presta un elemento en cada paso.

**Clausura**. Función corta escrita sin nombre. `|price| price * 2` recibe un precio y lo duplica.

`iter()` recorre referencias a los elementos sin gastar el vector. Si cada dato es `Copy`, como un entero, puedes añadir `copied()` para obtener valores en ese recorrido. Una expresión como `|price| price * 2` es una clausura: los nombres entre barras son sus parámetros. `map` aplica la clausura a cada elemento y produce otro iterador. `sum` pide todos esos resultados y los acumula. Anota el tipo del total para decirle a Rust qué tipo debe devolver.

```rust run
fn main() {
    let prices = vec![3, 5, 2];
    let total: i32 = prices.iter().copied().map(|price| price * 2).sum();
    println!("{} {}", total, prices[0]);
}
```

Predice antes de ejecutar: ¿cuánto suma el iterador? ¿Cambió el primer precio guardado?

Comprueba la salida del ejemplo.

```text
20 3
```

## Filtra sin perder la posición

`enumerate()` da una pareja de índice y valor, empezando en cero. Ponlo antes de `filter` si quieres conservar la posición original. `filter` presta cada pareja a la clausura para preguntarle si debe pasar. El patrón `|&(_, score)|` abre la referencia, ignora el índice en la condición y copia el entero. El bucle recibe la pareja completa. Si sólo necesitas contar cuántas pasaron, usa `count()` sobre el iterador filtrado.

```rust run
fn main() {
    let scores = vec![2, 7, 5];
    for (index, score) in scores.iter().copied().enumerate().filter(|&(_, score)| score >= 5) {
        println!("{} {}", index, score);
    }
}
```

Predice antes de ejecutar: ¿sale la posición del 5? ¿Qué índices esperarías si filtrases antes de numerar?

Comprueba la salida del ejemplo.

```text
1 7
2 5
```

## Errores típicos

`for score in scores` consume el vector. Después, `scores.len()` intenta prestarlo cuando ya se movió. Si necesitas usar el vector después del bucle, recórrelo con `scores.iter()`. El mensaje se ve así.

```text
error[E0382]: borrow of moved value: `scores`
```

- Un índice igual a la longitud queda fuera del vector. Si el índice llega de la entrada, verifica el límite antes de usarlo.
- Con `>` en el filtro pierdes los elementos iguales al mínimo. Prueba el valor exacto del límite.

## Para practicar

- Añade tres distancias a un vector y suma sólo las impares.
- Numera un vector de puntuaciones y muestra las posiciones donde el valor es cero.

## Palabras nuevas

- **Vector**. Colección ordenada que puede crecer.
- **Iterador**. Valor que entrega elementos uno por uno.
- **Clausura**. Función corta escrita sin nombre.
