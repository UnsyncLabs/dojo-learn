<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Clases

## Por qué importa

Una ficha de biblioteca guarda un código y un número de préstamos. Cuando tienes muchas fichas, una clase reúne los datos de cada una y las acciones que comparten. Así puedes actualizar una ficha y mostrar su estado desde el mismo objeto.

## Da a cada objeto sus propios datos

`class` define un tipo. Al llamar a ese tipo como si fuera una función construyes una instancia. Python llama a `__init__` con el objeto recién creado y los argumentos de la llamada. El primer parámetro suele llamarse `self` y representa esa instancia. Una asignación como `self.code = code` guarda un atributo que puedes leer después con un punto. Aquí dos instancias empiezan con el mismo contador y conservan códigos distintos.

```python run
class BookCard:
    def __init__(self, code):
        self.code = code
        self.loans = 0


first = BookCard("A")
second = BookCard("B")
print(first.code, first.loans)
print(second.code, second.loans)
```

Predice antes de correr. ¿Qué código tiene la segunda ficha? ¿Cuánto vale su contador?

## Usa métodos para cambiar el estado

Un método es una función definida en la clase que puede consultar y modificar los atributos de una instancia. En `first.borrow()` Python pasa `first` como `self`. Así puedes llamar al mismo método en diferentes instancias y cada una lleva su propia cuenta. Un método también puede devolver un valor calculado a partir de esos atributos. Si llamas otra vez al método que cambia el estado, parte del valor que quedó guardado en la llamada anterior.

```python run
class BookCard:
    def __init__(self, code):
        self.code = code
        self.loans = 0

    def borrow(self):
        self.loans += 1


first = BookCard("A")
second = BookCard("B")
first.borrow()
second.borrow()
first.borrow()
print(first.loans, second.loans)
```

Predice antes de correr. ¿Cuántos préstamos tendrá cada ficha? ¿A qué instancia pasa Python como `self` en la última llamada a `borrow`?

## Muestra cada objeto de una lista

`print(item)` pide a Python el texto de la instancia. Si defines `__str__`, ese método devuelve la cadena que quieres mostrar. Puedes construirla con una f-string, como en la unidad de formato. Una lista puede guardar instancias y puedes recorrerla como cualquier otra. Para mostrar una ficha por renglón usa un bucle e imprime cada objeto. Imprimir la lista completa usa la representación de depuración de sus elementos en vez de pedir el texto de cada uno con `str()`.

```python run
class BookCard:
    def __init__(self, code):
        self.code = code
        self.loans = 0

    def borrow(self):
        self.loans += 1

    def __str__(self):
        return f"{self.code}: {self.loans}"


items = [BookCard("B"), BookCard("A")]
items[1].borrow()
for item in items:
    print(item)
```

Predice antes de correr. ¿Qué ficha aparece primero? Si la primera llamada a `borrow` usara `items[0]`, ¿cómo cambiaría la salida?

## Errores típicos

- Si olvidaste `self.` al asignar dentro de `__init__`, solo creaste una variable local. Leer el atributo después puede dar `AttributeError: 'BookCard' object has no attribute 'code'`.
- Si omites `self` en la definición de un método, una llamada como `item.borrow()` da `TypeError` porque Python pasa un argumento a un método que declara cero.
- Devuelve texto desde `__str__`. Si imprimes dentro del método y dejas que devuelva `None`, Python da `TypeError: __str__ returned non-string (type NoneType)`.

## Para practicar

- Crea dos fichas con el mismo código y registra un préstamo en una sola. Comprueba el estado de cada ficha.
- Guarda tres fichas en una lista y muestra sus códigos ordenados por número de préstamos.
