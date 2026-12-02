<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Conjuntos y duplicados

Una lista de inscripciones puede incluir el mismo código varias veces. Si solo te interesa saber quién se inscribió o quién aparece también en otra actividad, un conjunto te permite trabajar con cada código una vez. Si además importa quién llegó primero, puedes combinar el conjunto con una lista.

## Guarda valores únicos

Un conjunto, o `set`, reúne elementos sin duplicados. Puedes escribir varios valores entre llaves, separados por comas. Usa `set()` para crear uno vacío y `add()` para registrar un valor. Si ya está presente, la cantidad de elementos queda igual. Puedes comprobar si contiene un valor con `in` y contar sus elementos con `len()`. Un conjunto carece de posiciones y su orden de recorrido no representa el orden de llegada.

```python run
badges = {"C", "A", "C"}
badges.add("B")
badges.add("A")
print(len(badges))
print("D" in badges)
```

Predice antes de ejecutar. ¿Cuántas veces cuenta `"C"`? ¿Alguna llamada a `add()` deja el tamaño igual?

## Combina conjuntos

La unión contiene los valores presentes en cualquiera de los conjuntos. Usa `|` para juntar dos listas de asistentes que ya convertiste en conjuntos. La intersección, escrita con `&`, contiene solo los valores que están en ambos. Estas operaciones producen conjuntos nuevos y dejan los originales disponibles. En las dos operaciones un código repetido sigue siendo un único elemento. Usa los tamaños o las comprobaciones de pertenencia cuando el orden en pantalla no importe.

```python run
morning = {"A", "B"}
afternoon = {"B", "C"}
either = morning | afternoon
both = morning & afternoon
print(len(either))
print(len(both))
print("C" in both)
```

Predice antes de ejecutar. ¿Qué código queda en ambos turnos? ¿Cuántos aparecen en al menos uno?

## Conserva el orden de llegada

Recorre la lista original y usa un conjunto para recordar lo que ya viste. Cuando encuentres un valor nuevo, añádelo al conjunto y guárdalo también al final de otra lista. Así puedes consultar rápidamente si un valor es repetido y usar la lista nueva para imprimir en orden de llegada. Decide si dos valores deben considerarse iguales antes de guardarlos. En el ejemplo, los códigos se comparan tal como están escritos.

```python run
arrivals = ["C", "B", "C", "A", "B"]
seen = set()
unique = []
for code in arrivals:
    if code not in seen:
        seen.add(code)
        unique.append(code)
for code in unique:
    print(code)
```

Predice antes de ejecutar. ¿Cuál será la primera línea? ¿Aparece una segunda línea para `"C"`?

## Errores típicos

- `{}` crea un diccionario vacío. Si luego llamas a `add()`, verás `AttributeError: 'dict' object has no attribute 'add'`.
- Un conjunto no se puede indexar. `badges[0]` da `TypeError: 'set' object is not subscriptable`.
- Si recorres directamente un conjunto al imprimir, el orden puede variar entre ejecuciones. Usa la lista de llegada si el orden forma parte del resultado.

## Para practicar

- Cuenta cuántos códigos aparecen en dos listas de reservas y cuántos aparecen en al menos una.
- Limpia una cola con reservas duplicadas. Incluye una reserva que se repita justo al final.
