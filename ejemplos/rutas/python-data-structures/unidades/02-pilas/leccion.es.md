<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Pilas

## Por qué importa

Al deshacer varios cambios, recuperas primero el estado que guardaste hace menos tiempo. Una pila conserva ese orden con dos operaciones sencillas y también te permite llevar la cuenta de símbolos pendientes.

## Trabaja desde la cima

Una pila sigue el orden **LIFO**, último en entrar, primero en salir. Piensa en bandejas apiladas: colocas una encima y retiras del mismo extremo. En una lista de Python puedes usar el final como cima. `append` agrega una bandeja y `pop()` retira y devuelve la de arriba. Puedes mirar la cima con `[-1]` si hay elementos. Esa consulta deja intacta la pila.

```python run
trays = []
trays.append("A")
trays.append("B")
print(trays[-1])
print(trays.pop())
print(trays[-1])
```

Predice antes de correr. ¿Qué bandeja miras primero? ¿Cuál queda cuando retiras la de arriba?

## Da nombre a las operaciones

Una clase `Stack` puede reunir la lista y sus operaciones. En este ejemplo, `push` guarda el elemento y `pop` devuelve `None` si la pila está vacía. Para deshacer un cambio, guarda el estado anterior justo antes de aplicar el nuevo. Si deshaces, retira y restaura el estado guardado. Un segundo intento puede así llegar a un estado más antiguo.

```python run
class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        if self.items:
            return self.items.pop()
        return None


history = Stack()
color = "A"
for new_color in ["B", "C"]:
    history.push(color)
    color = new_color
for _ in range(2):
    color = history.pop()
    print(color)
```

Predice antes de correr. ¿Qué estado devuelve cada extracción? ¿Qué tendría que pasar para volver a ver `C` después de deshacer?

## Empareja paréntesis pendientes

Cada apertura queda pendiente hasta que llega su cierre. Con una pila, la apertura más reciente es la que se cierra primero. Un cierre con la pila vacía invalida la secuencia en ese punto. Si terminas con aperturas en la pila, faltaron cierres. Puedes aplicar la misma idea a varios tipos de delimitadores si compruebas que cada cierre corresponda al tipo en la cima.

```python run
def is_balanced(text):
    pending = []
    for symbol in text:
        if symbol == "(":
            pending.append(symbol)
        elif pending:
            pending.pop()
        else:
            return False
    return not pending


print(is_balanced("(())"))
print(is_balanced("())("))
```

Predice antes de correr. Las dos cadenas tienen la misma cantidad de aperturas y cierres. ¿En qué carácter se detecta el problema de la segunda?

Para una pila de uso local, suele bastar una lista. Una clase te permite ofrecer operaciones con los nombres y las reglas que tu programa necesita. Estos costes corresponden a una pila sobre una lista de Python.

| Operación | Coste |
| --- | --- |
| Agregar o retirar en la cima | O(1) amortizado |
| Mirar la cima | O(1) |
| Buscar un elemento sin conocer su posición | O(n) en el peor caso |

Amortizado quiere decir que el coste se reparte entre muchas operaciones. Una operación aislada puede costar O(n) si la lista tiene que cambiar de tamaño y copiar elementos.

## Errores típicos

- Retirar del índice 0 cuando las nuevas entradas van al final. Así sale primero la más antigua.
- Llamar a `pop()` sobre una lista vacía. Python da `IndexError: pop from empty list`.
- Guardar el estado después de cambiarlo. Al deshacer recuperas el estado que ya tenías.
- Comprobar solo si sobra alguna apertura al final. Un cierre prematuro ya dejó la expresión inválida.

## Para practicar

- Simula tres cambios de tamaño y dos órdenes de deshacer, e imprime el tamaño después de cada orden.
- Adapta el ejemplo para comprobar también corchetes y prueba `([)]`.
