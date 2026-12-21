<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Herencia y composición

## Por qué importa

Un envío refrigerado comparte el peso y la tarifa por kilo de un envío normal, pero requiere un cargo adicional. Un pedido puede reunir varios envíos y sumar sus tarifas. La herencia te sirve para expresar el tipo especial y la composición para expresar lo que contiene el pedido.

## Extiende un tipo que ya existe

Los paréntesis en `class ColdParcel(Parcel)` indican de qué clase hereda. Un envío frío puede usar los atributos y métodos de un envío normal. Si la subclase define su propio `__init__`, llama a `super().__init__` para que la clase base prepare su parte del objeto. Después guarda los atributos extra. Si las dos clases tienen un método del mismo nombre, la subclase sobrescribe ese método. Puedes usar `super()` también ahí para reutilizar el cálculo base.

```python run
class Parcel:
    def __init__(self, weight):
        self.weight = weight

    def cost(self):
        return self.weight * 2


class ColdParcel(Parcel):
    def __init__(self, weight, fee):
        super().__init__(weight)
        self.fee = fee

    def cost(self):
        return super().cost() + self.fee


print(Parcel(3).cost())
print(ColdParcel(3, 5).cost())
```

Predice antes de correr. ¿Cuánto paga cada paquete? ¿Qué atributo prepara la clase base en ambos objetos?

## Reúne objetos mediante composición

Un pedido contiene envíos. Puedes modelarlo con un atributo que guarda una lista y un método que pide el costo a cada envío. Como ambos tipos entienden `cost()`, el pedido usa la misma llamada para todos. Usa `isinstance` cuando realmente necesites distinguir un tipo, por ejemplo para contar los envíos fríos. Una instancia de una subclase también cuenta como instancia de la clase base. En el ejemplo, `Order` copia la lista para poder cambiar sus miembros sin cambiar la lista entregada por quien llama. Los objetos dentro de ambas listas siguen siendo los mismos.

```python run
class Parcel:
    def cost(self):
        return 6


class ColdParcel(Parcel):
    def cost(self):
        return 11


class Order:
    def __init__(self, parcels):
        self.parcels = list(parcels)

    def total(self):
        return sum(parcel.cost() for parcel in self.parcels)


order = Order([ColdParcel(), Parcel(), ColdParcel()])
print(order.total())
print(sum(isinstance(parcel, Parcel) for parcel in order.parcels))
print(sum(isinstance(parcel, ColdParcel) for parcel in order.parcels))
```

Predice antes de correr. ¿Cuántos envíos satisfacen `isinstance(parcel, Parcel)`? ¿Cuántos necesitan frío?

## Acorta las clases de datos

En una clase que guarda datos puede repetirse mucho la asignación de argumentos a atributos. `@dataclass`, del módulo `dataclasses`, genera un `__init__` a partir de los campos que declares con anotaciones como `weight: int`. Puedes agregar tus propios métodos y usar los atributos desde ellos. Las anotaciones ayudan a describir el dato esperado. Si llamas al constructor con un texto donde anotaste `int`, Python no lo convierte ni lo rechaza automáticamente. Valida o convierte los valores que lleguen de fuera si el cálculo depende de ello.

```python run
from dataclasses import dataclass


@dataclass
class Parcel:
    weight: int
    wrap: int = 1

    def packed_weight(self):
        return self.weight + self.wrap


print(Parcel(4).packed_weight())
print(Parcel(4, 2).packed_weight())
```

Predice antes de correr. ¿Cuánto pesa un paquete con su envoltorio en cada caso? ¿Qué valor se usa cuando omites el segundo argumento?

## Errores típicos

- Si la subclase omite la inicialización base, un método puede fallar con `AttributeError` al acceder a un atributo que nunca se guardó.
- Usa `isinstance` para incluir subclases. La comparación exacta `type(parcel) is Parcel` deja fuera los envíos fríos.
- En una clase de datos, declara primero los campos obligatorios. Un campo obligatorio después de uno por defecto da `TypeError: non-default argument 'weight' follows default argument 'wrap'`.

## Para practicar

- Agrega un tipo de envío que cobre una cantidad fija por manejo y úsalo en el mismo pedido que un envío normal.
- Representa un artículo con una clase de datos y crea una caja que agrupe artículos y calcule su peso.
