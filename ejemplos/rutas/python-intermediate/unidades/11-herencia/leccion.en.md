<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Inheritance and composition

## Why it matters

A refrigerated parcel shares the weight and the rate per kilo of a regular parcel, but it needs an extra fee. An order can hold several parcels and add up their fees. Inheritance expresses the special type, and composition expresses what the order contains.

## Extend a type that already exists

The parentheses in `class ColdParcel(Parcel)` name the class it inherits from. A cold parcel can use the attributes and methods of a regular parcel. If the subclass defines its own `__init__`, call `super().__init__` so the base class can set up its part of the object. Then save the extra attributes. If both classes define a method with the same name, the subclass overrides that method. You can use `super()` there too to reuse the base calculation.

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

Predict before you run. How much does each parcel cost? Which attribute does the base class set on both objects?

## Combine objects through composition

An order contains parcels. You can model it with an attribute that holds a list and a method that asks each parcel for its cost. Since both types understand `cost()`, the order uses the same call for every parcel. Use `isinstance` when you need to distinguish a type, such as when counting cold parcels. An instance of a subclass also counts as an instance of the base class. Here `Order` copies the list so it can change its membership without changing the caller's list. The objects inside the two lists are still the same.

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

Predict before you run. How many parcels satisfy `isinstance(parcel, Parcel)`? How many need refrigeration?

## Shorten data classes

A class that holds data can repeat a lot of assignments from arguments to attributes. `@dataclass`, from the `dataclasses` module, generates an `__init__` from the fields you declare with annotations such as `weight: int`. You can add your own methods and use the attributes in them. Annotations help describe the value you expect. If you call the constructor with text where you annotated `int`, Python does not automatically convert or reject it. Validate or convert values that come from outside if your calculation depends on them.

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

Predict before you run. What is each parcel's weight with its wrapping? Which value is used when you leave out the second argument?

## Common mistakes

- If the subclass skips base initialization, a method can fail with an `AttributeError` when it reads an attribute that was never saved.
- Use `isinstance` to include subclasses. The exact comparison `type(parcel) is Parcel` leaves out cold parcels.
- In a data class, declare required fields first. A required field after a default gives `TypeError: non-default argument 'weight' follows default argument 'wrap'`.

## Try it

- Add a parcel type with a fixed handling fee and use it in the same order as a regular parcel.
- Represent an item with a data class and create a box that holds items and calculates their weight.
