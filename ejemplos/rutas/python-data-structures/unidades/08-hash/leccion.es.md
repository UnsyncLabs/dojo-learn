<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Tablas hash

## Por qué importa

Para encontrar una ficha por su código, podrías recorrer todo el archivo. Una tabla hash te dirige a un grupo pequeño de fichas candidatas y luego te deja comprobar cuál tiene el código exacto.

## Convierte la clave en un número de cubeta

Imagina una lista de cubetas numeradas desde cero. Una **función hash** transforma la clave en un número. En este modelo sumamos el valor que devuelve `ord` para cada carácter y tomamos el residuo de dividir la suma entre la cantidad de cubetas. El residuo siempre da un índice válido si hay al menos una cubeta. Con la misma clave y la misma cantidad de cubetas, llegas al mismo índice. Esta regla sencilla nos permite calcular ejemplos a mano.

```python run
def bucket_index(key, size):
    return sum(ord(letter) for letter in key) % size


for key in ["AB", "BA", "C"]:
    print(key, bucket_index(key, 4))
```

Predice antes de correr. ¿Qué cubeta comparten `AB` y `BA`? Con cuatro cubetas, ¿qué índices puede producir el residuo?

## Guarda varias claves en una cubeta

Dos claves distintas pueden dar el mismo índice. Eso es una **colisión**. En este modelo cada cubeta tiene una lista de pares de clave y valor. Para insertar, busca la clave exacta en su lista. Si aparece, actualiza su par en el mismo lugar. Si es nueva, ponla al final de la cubeta. Para consultar, elige la cubeta y recorre sus pares hasta encontrar la clave. El orden de las claves de cada cubeta es el de llegada.

```python run
def bucket_index(key, size):
    return sum(ord(letter) for letter in key) % size


def store(buckets, key, value):
    bucket = buckets[bucket_index(key, len(buckets))]
    for index, (saved_key, _) in enumerate(bucket):
        if saved_key == key:
            bucket[index] = (key, value)
            return
    bucket.append((key, value))


def lookup(buckets, key):
    for saved_key, value in buckets[bucket_index(key, len(buckets))]:
        if saved_key == key:
            return value
    return None


buckets = [[] for _ in range(4)]
store(buckets, "BA", 3)
store(buckets, "AB", 7)
store(buckets, "BA", 9)
print(buckets[3])
print(lookup(buckets, "G"))
```

Predice antes de correr. ¿En qué orden quedan las dos claves de la cubeta? ¿Qué devuelve buscar un código ausente que cae en esa cubeta?

## Observa cuán llenas están las cubetas

El **factor de carga** es el número de claves distintas dividido entre el número de cubetas. Mide cuántas claves hay por cubeta en promedio, aunque una cubeta concreta puede tener muchas más. Con una función que reparte bien las claves, mantener bajo ese factor acorta la búsqueda promedio. Si creas más cubetas, vuelve a calcular el índice de cada clave: al cambiar el divisor, la clave puede pasar a otra posición. La función de este ejemplo conserva todas las letras en la suma, pero pierde el orden de esas letras.

```python run
keys = ["AB", "BA", "C", "E"]
for size in [2, 4]:
    buckets = [[] for _ in range(size)]
    for key in keys:
        index = sum(ord(letter) for letter in key) % size
        buckets[index].append(key)
    print(len(keys) / size, buckets)
```

Predice antes de correr. ¿Cómo cambia el factor al pasar de 2 a 4 cubetas? ¿Qué par de claves sigue junto?

La tabla cuenta el trabajo con claves de longitud acotada. Con cadenas más largas hay que añadir el coste de leer sus caracteres al calcular el índice y al compararlas. Los costes de insertar suponen que no cambias el número de cubetas en esa operación.

| Operación con n claves | Promedio con buen reparto y carga acotada | Peor caso |
| --- | --- | --- |
| Consultar una clave | O(1) | O(n) |
| Insertar o actualizar una clave | O(1) amortizado | O(n) |

En Python usa `dict` para asociar claves con valores y `set` para comprobar pertenencia. Ambos se apoyan en hashes y gestionan internamente el espacio y las colisiones. Una clave debe ser **hasheable**: el hash que usa Python debe mantenerse estable y las claves iguales deben compartirlo. Usa claves inmutables como enteros o cadenas. Una tupla sirve si todos sus elementos son hasheables.

## Errores típicos

- Tratar la coincidencia de cubeta como coincidencia de clave. Compara la clave completa antes de devolver el valor.
- Crear las cubetas con `[[]] * size`. Todas las posiciones apuntan a la misma lista.
- Usar una lista como clave de un diccionario de Python. El intérprete da `TypeError: unhashable type: 'list'`.

## Para practicar

- Encuentra tres claves distintas que terminen en una sola cubeta. Busca una cuarta ausente en esa misma cubeta.
- Reparte las mismas claves con dos y con cinco cubetas. Compara el factor de carga y la longitud de la cubeta más llena.
