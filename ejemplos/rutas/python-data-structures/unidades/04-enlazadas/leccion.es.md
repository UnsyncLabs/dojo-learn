<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Listas enlazadas

## Por qué importa

A veces ya sabes dónde quieres insertar o retirar un elemento y solo necesitas modificar lo que apunta hacia él. Una lista enlazada te ayuda a entender esa operación y cómo varios objetos pueden formar una estructura al guardar referencias entre sí.

## Une objetos y recorre los enlaces

Cada **nodo** guarda un valor y un atributo `next`. Por primera vez, un objeto de la ruta guarda directamente una referencia a otro objeto de su misma clase. Si escribes `first.next = second`, el atributo y el nombre `second` te llevan al mismo nodo. Cuentas con una referencia `head` al primer nodo. El último tiene `next` igual a `None`, y en una lista vacía `head` también vale `None`.

```text
1. head -> [3] -> None       [7] -> None
2. head -> [3] -> [7] -> None
```

Primero hay dos objetos separados. Después de asignar `first.next`, puedes llegar a los dos desde `head`. Para recorrer, avanza una referencia auxiliar de nodo en nodo hasta encontrar `None`.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


first = Node(3)
second = Node(7)
head = first
first.next = second
current = head
while current is not None:
    print(current.value)
    current = current.next
```

Predice antes de correr. ¿Qué orden sale? ¿Qué queda accesible desde `head` si asignas `None` a `first.next`?

## Cambia los enlaces en el orden correcto

Para insertar después de un nodo conocido, guarda primero el camino hacia la parte que sigue. En el dibujo, el nodo con valor 5 se enlaza con el 7 antes de cambiar la salida del 3. Si actualizas primero el enlace del 3, su `next` ya lleva al 5 y puedes perder la única referencia al resto de la cadena.

```text
1. head -> [3] -> [7] -> None
2. new  -> [5] -> [7] -> None
3. head -> [3] -> [5] -> [7] -> None
```

Para borrar en medio, haz que el nodo anterior apunte directamente al siguiente del que borras. Al insertar al inicio, enlaza el nuevo nodo con el inicio viejo antes de mover `head`. Para borrar al inicio, mueve `head` al nodo siguiente si existe un primer nodo.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


head = Node(3)
head.next = Node(7)
new = Node(5)
new.next = head.next
head.next = new
print(head.next.value)

head.next = head.next.next
print(head.next.value)
```

Predice antes de correr. ¿Qué enlace se consulta al saltar el 5? ¿Qué valor imprime el programa tras el borrado?

## Invierte una cadena sin perder el resto

Al invertir, conserva una referencia al siguiente nodo antes de cambiar el enlace del actual. Apunta el nodo actual hacia la parte ya invertida y avanza usando la referencia que guardaste. El primer nodo que visitas queda con `next` igual a `None`. Al llegar al final, el último nodo visitado pasa a ser el nuevo inicio.

```python run
class Node:
    def __init__(self, value, following=None):
        self.value = value
        self.next = following


head = Node(3, Node(5, Node(7)))
previous = None
current = head
while current is not None:
    following = current.next
    current.next = previous
    previous = current
    current = following
head = previous

current = head
while current is not None:
    print(current.value)
    current = current.next
```

Predice antes de correr. ¿Qué valores imprime el recorrido? Justo después de invertir el primer enlace, ¿qué variable permite llegar al segundo nodo original?

| Operación | Lista enlazada simple | Lista de Python |
| --- | --- | --- |
| Acceder por índice | O(n) en el peor caso | O(1) |
| Insertar o borrar al inicio | O(1) | O(n) |
| Insertar o borrar tras un predecesor conocido | O(1) | O(n) en el peor caso |
| Invertir | O(n) | O(n) |

Si debes buscar el predecesor, esa búsqueda puede costar O(n). En Python suele convenir `list` para acceso por índice y `deque` para operar en ambos extremos. Los nodos explícitos sirven cuando quieres controlar los enlaces.

## Errores típicos

- Leer `current.next` cuando `current` ya vale `None`. Python da `AttributeError: 'NoneType' object has no attribute 'next'`.
- Apuntar un nodo hacia sí mismo sin querer. Un recorrido que espera llegar a `None` se queda dando vueltas.
- Mover `head` para recorrer cuando todavía necesitas conservar el inicio. Usa otra referencia para avanzar.

## Para practicar

- Dibuja y ejecuta la inserción al inicio de una cadena vacía y luego en una con dos nodos.
- Invierte una cadena dos veces y comprueba el orden de los valores después de cada inversión.
