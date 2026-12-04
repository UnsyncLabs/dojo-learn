<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Booleanos y condicionales

**Condición**. Pregunta con respuesta verdadera o falsa. Por ejemplo, ¿`level >= 8`?

Un programa puede ajustar su respuesta según lo que recibe. Por ejemplo, puede elegir una señal según el nivel de agua o comprobar dos requisitos de acceso. En esta unidad vas a convertir reglas de ese tipo en decisiones que puedas probar.

## Compara valores

**Booleano**. Valor de verdad. `8 > 3` tiene el valor `True`.

Una comparación produce un booleano: `True` o `False`. Con `==` preguntas si dos valores son iguales y con `!=` preguntas si son distintos. Los operadores `<` y `>` dejan fuera el límite. Sus versiones `<=` y `>=` lo incluyen. Si una norma dice «al menos ocho», compara el número con ocho usando el operador que incluye el límite. Puedes imprimir el resultado booleano durante una prueba para ver cómo se interpreta la regla.

```python run
points = 8
print(points == 8)
print(points > 8)
print(points >= 8)
```

Predice antes de ejecutar: ¿cuál de las tres comparaciones da un resultado distinto de las otras dos?

Comprueba la salida del ejemplo.

```text
True
False
True
```

## Combina requisitos

Usa `and` para exigir ambas condiciones, `or` para aceptar una o las dos y `not` para invertir una condición. Da nombres claros a los valores booleanos para que una regla compuesta se lea en voz alta. Cuando agrupes condiciones, añade paréntesis para indicar qué partes van juntas. En el ejemplo, una persona necesita un pase normal o de invitado, pero cualquiera de los dos queda invalidado si el acceso está bloqueado.

```python run
has_pass = False
has_guest_pass = True
blocked = False
print((has_pass or has_guest_pass) and not blocked)
```

Predice antes de ejecutar: ¿se concede el acceso? ¿Qué cambia si `blocked` pasa a `True`?

Comprueba la salida del ejemplo.

```text
True
```

## Elige una rama

**Rama**. Camino que toma el código según una condición. `else` cubre los casos restantes.

**Sangría**. Espacios al empezar una línea. Cuatro espacios marcan qué instrucción queda dentro de un `if` de nivel superior.

`if` comprueba la primera condición. Si es falsa, Python pasa al siguiente `elif`, cuando lo hay. Ejecuta solo la primera rama cuya condición sea verdadera. Si ninguna lo es, ejecuta `else` si lo escribiste. Los dos puntos cierran cada cabecera y la sangría indica qué instrucciones pertenecen a esa rama. En una clasificación por umbrales crecientes, revisa si alguna condición general podría impedir llegar a una más específica.

```python run
level = 12
if level >= 12:
    print("H")
elif level >= 6:
    print("M")
else:
    print("L")
```

Predice antes de ejecutar: ¿qué letra sale? ¿Qué cambiaría si comprobaras el umbral de 6 primero?

Comprueba la salida del ejemplo.

```text
H
```

## Errores típicos

`if level = 12:` intenta guardar un valor donde hace falta una pregunta. Cambia `=` por `==` para comprobar si el valor es 12. El mensaje se ve así.

```text
SyntaxError: invalid syntax. Maybe you meant '==' or ':=' instead of '='?
```

- Si dejas la primera instrucción al mismo nivel que el `if`, obtendrás un `IndentationError: expected an indented block`.
- Prueba el valor exacto del umbral. `>` y `>=` pueden dar la misma respuesta en todos tus ejemplos salvo en el límite.

## Para practicar

- Clasifica una medición en tres bandas y prueba los dos límites.
- Decide si abre una puerta con dos tipos de permiso y una señal de cierre.

## Palabras nuevas

- **Condición**. Pregunta con respuesta verdadera o falsa.
- **Booleano**. Valor de verdad.
- **Rama**. Camino que toma el código según una condición.
- **Sangría**. Espacios al empezar una línea.
