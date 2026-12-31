<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Colas y deque

## Por qué importa

Si varias personas piden turno para usar una mesa de trabajo, puedes atenderlas en el orden en que llegaron. Una cola guarda los turnos pendientes y te permite tomar el del frente conforme se libera la mesa.

## Atiende el turno más antiguo

Una cola sigue el orden **FIFO**, primero en entrar, primero en salir. Cada turno nuevo va detrás de los que ya esperan. En una lista se puede agregar al final con `append` y retirar del frente con `pop(0)`. Al quitar la primera posición, Python desplaza una posición hacia la izquierda las referencias que quedan. Cuantos más turnos haya, más referencias tiene que mover.

```python run
line = ["C", "A", "B"]
print(line.pop(0))
print(*line)
```

Predice antes de correr. ¿Qué código sale primero? ¿Cuántos elementos se desplazan al retirarlo?

## Deja que deque trabaje en los extremos

Importa `deque` de `collections`, el módulo que conociste en Python intermedio. Un `deque` organiza sus elementos en bloques y permite operar por ambos extremos sin desplazar todos los elementos. Para una cola, usa `append` para agregar al final y `popleft` para retirar y devolver lo que hay al frente. Si alguien necesita otro turno, vuelve a poner su código al final para que avancen los que esperaban.

```python run
from collections import deque

line = deque(["C", "A", "B"])
first = line.popleft()
print(first)
line.append(first)
print(line.popleft())
print(*line)
```

Predice antes de correr. ¿En qué orden se atienden los turnos y quién queda esperando después de las dos extracciones?

En Python, elige `deque` para una cola que vive dentro de un programa. Para consultar muchas posiciones por índice, una lista ofrece acceso directo incluso en el centro. La tabla compara una cola de `n` elementos utilizando ambos tipos.

| Operación | Lista | deque |
| --- | --- | --- |
| Agregar al final | O(1) amortizado | O(1) |
| Retirar del frente | O(n) | O(1) |
| Consultar el frente sin retirar | O(1) | O(1) |
| Consultar una posición cerca del centro | O(1) | O(n) |

## Conserva solo lo reciente

Con `deque(maxlen=3)` puedes conservar hasta tres elementos. Cuando agregas por la derecha a una cola llena, el más antiguo cae automáticamente por la izquierda. Esto sirve para guardar lecturas recientes. Los turnos pendientes normalmente se tienen que conservar, así que puedes usar un `deque` sin límite para la espera y otro con límite para el historial de quienes ya pasaron.

```python run
from collections import deque

recent = deque(maxlen=3)
for reading in [8, 2, 9, 4, 7]:
    recent.append(reading)
print(list(recent))
```

Predice antes de correr. ¿Qué dos lecturas salen de la ventana y en qué orden quedan las demás? ¿Qué se imprime si cambias la capacidad a cero?

## Errores típicos

- Usar `pop()` cuando agregas con `append`. Al sacar por el mismo extremo atiendes primero el turno más reciente.
- Extraer con `popleft()` de una cola vacía. Python da `IndexError: pop from an empty deque`. Comprueba si hay un turno antes de sacarlo.
- Poner un límite a la espera cuando necesitas conservar todos los turnos. Al llenarse, el siguiente ingreso descarta el turno más antiguo.

## Para practicar

- Simula tres llegadas y cuatro intentos de atención. Muestra cuándo se queda vacía la fila.
- Mantén una ventana de cuatro lecturas e imprime su suma tras cada llegada.
