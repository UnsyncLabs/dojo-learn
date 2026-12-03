<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Parseo y errores

**Registro**. Línea cuyos datos van juntos. En `cabin, 12`, `cabin` y `12` son dos campos del registro.

Un registro copiado a mano puede traer separadores de más o letras donde esperabas una cantidad. Antes de calcular, separa los campos, comprueba que tengan la forma esperada e intenta convertir los que representan números. Así puedes responder a una línea inválida y todavía usar las demás.

## Separa y cuenta los campos

**Separador**. Carácter que divide los campos. La coma separa los dos datos de `cabin, 12`.

`split()` separa una cadena y devuelve una lista. Si le das un separador explícito, como la coma, separa en cada aparición. Dos comas seguidas dejan un campo vacío entre ellas. Comprueba cuántos campos hay antes de acceder por índice. Puedes quitar espacios de los extremos de cada campo con `strip()` si el formato los permite. Escribe `cabina, 12` en la caja de entrada y repite con `cabina,,12`.

```python run
fields = input().split(",")
if len(fields) == 2:
    print(fields[1].strip())
else:
    print("ERROR")
```

Predice antes de ejecutar: ¿En cuál de las dos pruebas hay tres campos? ¿Qué pasa si mantienes la coma y borras el número?

Comprueba la salida del ejemplo.

```text
12
```

## Controla una conversión inválida

**Excepción**. Señal que cambia el curso normal del programa. `int("fish")` provoca `ValueError`.

Convertir con `int()` puede provocar `ValueError` si la cadena no representa un entero. Coloca la conversión dentro de `try` y usa `except ValueError` para decidir qué hacer en ese caso. Mantén en el bloque `try` solo la operación cuyo error esperas. Así sabes de dónde viene la excepción que manejas. Escribe `7` para probar la conversión y luego cambia la entrada por `7.5`.

```python run
text = input()
try:
    quantity = int(text)
except ValueError:
    print("ERROR")
else:
    print(quantity + 1)
```

Predice antes de ejecutar: ¿En cuál de las pruebas se ejecuta el `else`? ¿Qué salida esperas si escribes `0`?

Comprueba la salida del ejemplo.

```text
8
```

## Aplica las reglas del dato

Un entero puede ser válido para Python y quedar fuera del rango que acepta un programa. Haz la comprobación de rango después de convertir. Si un bucle procesa registros independientes, `continue` permite descartar uno y pasar al siguiente. En la caja de entrada escribe `-2`, `pez` y `0`, cada uno en una línea. Este ejemplo cuenta cuántas cantidades no negativas puede usar de las tres líneas.

```python run
accepted = 0
for record in range(3):
    text = input()
    try:
        quantity = int(text)
    except ValueError:
        continue
    if quantity < 0:
        continue
    accepted = accepted + 1
print(accepted)
```

Predice antes de ejecutar: ¿Qué comprobación rechaza cada una de las dos primeras líneas? ¿Se cuenta la tercera?

Comprueba la salida del ejemplo.

```text
1
```

## Errores típicos

`int("7.5")` no puede convertir ese texto en un entero. Si el formato pide enteros, captura `ValueError` y trata esa lectura como inválida. El mensaje se ve así.

```text
ValueError: invalid literal for int() with base 10: '7.5'
```

- Si indexas el segundo campo de una línea sin coma, verás `IndexError: list index out of range`.
- Si incrementas el contador antes de validar una línea, también acabarás contando datos descartados.

## Para practicar

- Separa un par de campos por una barra y comprueba que ninguno quede vacío después de quitar espacios.
- Lee varias mediciones enteras en un rango cerrado y cuenta cuántas quedan fuera. Incluye una entrada que ni siquiera se pueda convertir.

## Palabras nuevas

- **Registro**. Línea cuyos datos van juntos.
- **Separador**. Carácter que divide los campos.
- **Excepción**. Señal que cambia el curso normal del programa.
