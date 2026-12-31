<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Árboles binarios de búsqueda

## Por qué importa

Si recibes códigos de piezas fuera de orden y quieres consultarlos mientras llegan, un árbol de búsqueda guarda cada código en una rama según su valor. También permite leer todos los códigos en orden al recorrer las ramas de izquierda a derecha.

## Inserta a partir de la raíz

La **raíz** es el primer nodo que consultas. Cada nodo guarda un valor y hasta dos hijos. Todos los valores de la rama izquierda son menores que el del nodo y todos los de la derecha son mayores. Esta regla vale en todos los niveles. Aquí ignoramos los valores repetidos. Usa `None` para representar un hijo ausente o un árbol vacío.

```text
    8
   / \
  3   10
   \
    6
```

Al insertar, compara con el nodo actual y sigue un solo lado. Cuando llegas a `None`, devuelve el nuevo nodo. La llamada que te envió a ese lado guarda la referencia devuelta. Para insertar el primer valor también debes guardar el resultado, esta vez como raíz.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(node, value):
    if node is None:
        return Node(value)
    if value < node.value:
        node.left = insert(node.left, value)
    elif value > node.value:
        node.right = insert(node.right, value)
    return node


root = None
for value in [8, 3, 10, 6, 3]:
    root = insert(root, value)
print(root.left.value, root.left.right.value)
```

Predice antes de correr. ¿Qué comparaciones llevan a 6 hasta su sitio? ¿Qué referencias cambian al insertar el segundo 3?

## Busca por una rama y recorre las dos

Para buscar 6 en el dibujo partes de 8. Como 6 es menor, vas a 3. Como es mayor que 3, vas a su derecha y lo encuentras. Cada comparación descarta una rama entera. Si llegas a un hijo ausente, el valor no está en el árbol.

Para leer todos los valores en orden ascendente, visita primero el subárbol izquierdo, después el nodo y por último el subárbol derecho. La recursión permite aplicar la misma secuencia a cada hijo. El caso base es un nodo ausente.

```python run
class Node:
    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def search(node, target):
    while node is not None and target != node.value:
        if target < node.value:
            node = node.left
        else:
            node = node.right
    return node is not None


def show_in_order(node):
    if node is not None:
        show_in_order(node.left)
        print(node.value)
        show_in_order(node.right)


root = Node(8, Node(3, right=Node(6)), Node(10))
show_in_order(root)
print(search(root, 7))
```

Predice antes de correr. ¿Qué nodo sale justo antes de 8? ¿Qué nodo consultas al final cuando buscas 7?

## Mide la altura

La altura es el número de enlaces del camino más largo de la raíz a una hoja, un nodo sin hijos. Una hoja tiene altura 0 y asignamos altura -1 al árbol vacío. Insertar datos ya ordenados puede producir una sola cadena hacia la derecha. Entonces una búsqueda puede visitar cada nodo.

```python run
class Node:
    def __init__(self, value):
        self.value = value
        self.left = None
        self.right = None


def insert(node, value):
    if node is None:
        return Node(value)
    if value < node.value:
        node.left = insert(node.left, value)
    elif value > node.value:
        node.right = insert(node.right, value)
    return node


def height(node):
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


for values in [[3, 6, 8, 10], [8, 3, 10, 6]]:
    root = None
    for value in values:
        root = insert(root, value)
    print(height(root))
```

Predice antes de correr. ¿Cuántos enlaces tiene el camino más largo en cada árbol? ¿Cuál deja el 10 más cerca de la raíz?

| Operación con n nodos | Promedio al insertar en orden aleatorio | Peor caso |
| --- | --- | --- |
| Buscar o insertar | O(log n) | O(n) |
| Recorrer en orden o medir la altura | O(n) | O(n) |

Para pertenencia, en Python suele bastar un `set`. Si tienes una lista ordenada de consultas frecuentes y pocas inserciones, puedes usar `bisect`, que viste en la unidad 6. Los árboles con balanceo reorganizan ramas para mantener poca altura. Aquí practicamos inserción y consulta.

## Errores típicos

- Guardar los valores mayores a la izquierda mientras la búsqueda los espera a la derecha.
- Ignorar la referencia que devuelve la inserción y perder el hijo recién creado.
- Contar nodos al medir una altura definida en enlaces.

## Para practicar

- Dibuja qué referencias cambian al insertar 4 y luego 5 en el árbol del dibujo.
- Inserta los mismos cinco números en dos órdenes e identifica la búsqueda que más se alarga.
