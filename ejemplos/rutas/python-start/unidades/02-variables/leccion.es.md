<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Variables y aritmética

**Variable**. Nombre bajo el que guardas un valor. En `price = 4`, el nombre es `price`.

**Operador**. Signo que pide una operación. `+` suma y `*` multiplica.

Con nombres claros puedes cambiar el precio de un artículo una sola vez y volver a calcular todo lo que depende de él. Los operadores de esta unidad te ayudan a calcular importes, repartir cantidades y trabajar con medidas.

## Guarda números con nombres

En una asignación, Python calcula el lado derecho y guarda el valor bajo el nombre que aparece a la izquierda. Un entero, de tipo `int`, sirve para contar unidades completas. Un número de tipo `float` permite representar cantidades con parte fraccionaria, como un precio de `1.25`. En el código, usa punto decimal. Puedes reutilizar el nombre tantas veces como necesites. Si reasignas un precio después de haber calculado un total, ese total conserva el valor que tenía hasta que vuelvas a calcularlo.

```python run
price = 1.25
quantity = 4
total = price * quantity
price = 2.5
print(total)
print(price * quantity)
```

Predice antes de ejecutar: ¿qué precio se usó para guardar `total`? ¿Qué precio se usa en la última línea?

Comprueba la salida del ejemplo.

```text
5.0
10.0
```

## Agrupa las operaciones

Python ejecuta las potencias `**` antes que la multiplicación `*` y la división `/`. Estas tienen prioridad sobre la suma `+` y la resta `-`. Usa paréntesis para cambiar ese orden o hacer visible tu intención. Si quieres calcular el área de un mosaico cuadrado a partir de la medida total de un lado, decide primero qué valores componen ese lado. Cuando divides con `/`, el resultado es un `float` aunque la división sea exacta.

```python run
width = 3
border = 2
print((width + border) ** 2)
print(width + border ** 2)
print(8 / 4)
```

Predice antes de ejecutar: ¿cuál de las dos primeras expresiones eleva toda la suma al cuadrado? ¿Cómo se verá la tercera salida?

Comprueba la salida del ejemplo.

```text
25
7
2.0
```

## Reparte y comprueba qué sobra

**Cociente**. Resultado de dividir. En `14 // 4`, el cociente entero es 3.

Para repartir una cantidad no negativa en grupos de tamaño positivo, la división entera `//` da el número de grupos completos y `%` devuelve el resto. Juntos te permiten reconstruir la cantidad original multiplicando el cociente por el tamaño del grupo y añadiendo lo que sobra. Con números negativos, `//` redondea hacia abajo. Así, `-5 // 2` da `-3`.

```python run
tracks = 14
per_disc = 4
print(tracks // per_disc)
print(tracks % per_disc)
```

Predice antes de ejecutar: si cambias `tracks` a 16, ¿qué valor debería aparecer como resto?

Comprueba la salida del ejemplo.

```text
3
2
```

## Errores típicos

`7 / 0` intenta dividir entre cero. Antes de dividir, verifica que el número de abajo no sea cero. Para repartir objetos en grupos, el tamaño del grupo tiene que ser positivo. El mensaje se ve así.

```text
ZeroDivisionError: division by zero
```

- Si escribes `1,25`, Python no lo interpreta como un decimal. Escribe `1.25` para representar ese valor.
- Para contar grupos completos usa `//`. La operación `14 / 4` incluye la parte fraccionaria.

## Para practicar

- Calcula la superficie de un suelo cuadrado tras añadir una franja en dos bordes opuestos.
- Reparte 29 naranjas en bolsas de 6. Comprueba el cociente y el resto al probar 30 y 31.

## Palabras nuevas

- **Variable**. Nombre bajo el que guardas un valor.
- **Operador**. Signo que pide una operación.
- **Cociente**. Resultado de dividir.
