<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Clases y objetos

Una **clase** es un molde que describe un tipo de cosa: qué datos tiene y qué sabe hacer. Un **objeto** es una cosa concreta hecha con ese molde. `String` es una clase y `"hola"` es un objeto de esa clase. Ahora vas a crear tus propias clases.

## Tu primera clase

```java run
public class Main {
    public static void main(String[] args) {
        Dog a = new Dog();
        a.name = "Rex";
        a.age = 3;
        Dog b = new Dog();
        b.name = "Luna";
        b.age = 5;
        System.out.println(a.name + " " + a.age);
        System.out.println(b.name + " " + b.age);
    }
}

class Dog {
    String name;
    int age;
}
```

Predice antes de ejecutar: ¿qué dos líneas salen?

- `class Dog` va **fuera** de `Main`, en el mismo archivo, y sin `public` (más abajo verás por qué).
- `name` y `age` son **campos**: variables que tiene cada objeto. Cada perro tiene los suyos.
- `new Dog()` crea un objeto nuevo. `a` y `b` son dos perros distintos.
- Con un punto accedes a los campos de un objeto: `a.name`.

## Constructor: crear el objeto ya listo

Rellenar cada campo a mano es pesado y fácil de olvidar. Un **constructor** es un método especial que se ejecuta al hacer `new`. Se llama igual que la clase y no lleva tipo de retorno.

```java run
public class Main {
    public static void main(String[] args) {
        Dog a = new Dog("Rex", 3);
        Dog b = new Dog("Luna", 5);
        System.out.println(a.name + " " + b.age);
    }
}

class Dog {
    String name;
    int age;

    Dog(String name, int age) {
        this.name = name;
        this.age = age;
    }
}
```

Predice antes de ejecutar: ¿qué imprime?

`this` significa "este objeto". `this.name` es el campo y `name` a secas es el parámetro. Así puedes usar el mismo nombre para los dos sin confundirlos.

## Métodos de instancia: lo que el objeto sabe hacer

Un método escrito dentro de la clase, **sin** `static`, pertenece a cada objeto. Puede usar los campos de ese objeto directamente. Se llama con un punto, como `texto.length()`.

```java run
public class Main {
    public static void main(String[] args) {
        Rectangle r = new Rectangle(4, 3);
        System.out.println(r.area());
        r.width = 10;
        System.out.println(r.area());
        System.out.println(r.describe());
    }
}

class Rectangle {
    int width;
    int height;

    Rectangle(int width, int height) {
        this.width = width;
        this.height = height;
    }

    int area() {
        return width * height;
    }

    String describe() {
        return width + "x" + height;
    }
}
```

Predice antes de ejecutar: ¿qué tres líneas salen?

El mismo método `area()` da resultados distintos según el objeto, porque usa los campos de ese objeto.

## private: proteger los datos

Si cualquiera puede escribir `account.balance = -500`, el objeto puede quedar en un estado sin sentido. Con `private` el campo solo se puede tocar desde dentro de la clase. Desde fuera se usan métodos que comprueban las reglas.

```java run
public class Main {
    public static void main(String[] args) {
        Account acc = new Account(100);
        acc.withdraw(30);
        acc.withdraw(500);
        System.out.println(acc.getBalance());
    }
}

class Account {
    private int balance;

    Account(int balance) {
        this.balance = balance;
    }

    void withdraw(int amount) {
        if (amount <= balance) {
            balance = balance - amount;
        }
    }

    int getBalance() {
        return balance;
    }
}
```

Predice antes de ejecutar: ¿qué saldo queda?

Un método como `getBalance()`, que solo devuelve un campo, se llama **getter**.

## Por fin: static y public class Main

Ahora el molde tiene sentido completo:

- **static** quiere decir "de la clase, no de cada objeto". Un método `static` se puede llamar sin crear ningún objeto. Por eso `main` es `static`: Java lo llama al arrancar, cuando todavía no existe ningún objeto. Y por eso, en la unidad 6, tus métodos llevaban `static`: los llamabas desde `main` sin crear un `Main`. Los métodos de esta unidad no lo llevan porque cada uno trabaja con los campos de un objeto concreto.
- **public** quiere decir "visible desde fuera". `main` es `public` para que Java pueda llamarlo.
- **public class Main**: en un archivo solo puede haber una clase `public`, y el archivo debe llamarse como ella, `Main.java`. Por eso tus clases nuevas van sin `public`.

## Errores típicos

Llamar al constructor sin los datos que pide:

```
Main.java:3: error: constructor Dog in class Dog cannot be applied to given types;
        Dog d = new Dog();
                ^
  required: String
  found:    no arguments
  reason: actual and formal argument lists differ in length
```

El constructor pide un `String` (`required`) y no le diste nada (`found`). Si escribes un constructor con parámetros, `new Dog()` sin datos deja de existir.

Tocar un campo `private` desde fuera:

```
Main.java:4: error: name has private access in Dog
        System.out.println(d.name);
                            ^
```

Usa un getter, como `d.getName()`, o quita `private` si de verdad no hace falta protegerlo.

Poner `public` en una segunda clase:

```
Main.java:7: error: class Dog is public, should be declared in a file named Dog.java
public class Dog {
       ^
```

Solo `Main` lleva `public`. Borra `public` delante de `class Dog`.

## Palabras nuevas

- **Clase**: molde que define los campos y métodos de un tipo de objeto.
- **Objeto**: cosa concreta creada con `new` a partir de una clase.
- **Campo**: variable que tiene cada objeto.
- **Constructor**: método con el nombre de la clase que prepara el objeto al hacer `new`.
- **this**: el objeto con el que se está trabajando.
- **Método de instancia**: método sin `static` que usa los campos del objeto.
- **private**: solo accesible desde dentro de la clase.
- **Getter**: método que devuelve el valor de un campo.
- **static**: de la clase, no de un objeto; se llama sin crear objetos.
