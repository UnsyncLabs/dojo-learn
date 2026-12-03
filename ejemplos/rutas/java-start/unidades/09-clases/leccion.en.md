<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Claude (Opus 5.5)
SPDX-License-Identifier: MIT -->

# Classes and objects

A **class** is a mold that describes a kind of thing: what data it has and what it can do. An **object** is one concrete thing made with that mold. `String` is a class and `"hello"` is an object of that class. Now you are going to create your own classes.

## Your first class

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

Predict before you run: which two lines come out?

- `class Dog` goes **outside** `Main`, in the same file, and without `public` (you will see why below).
- `name` and `age` are **fields**: variables that each object has. Each dog has its own.
- `new Dog()` creates a new object. `a` and `b` are two different dogs.
- With a dot you reach an object's fields: `a.name`.

## Constructor: creating the object ready to use

Filling in each field by hand is tedious and easy to forget. A **constructor** is a special method that runs when you do `new`. It has the same name as the class and no return type.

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

Predict before you run: what does it print?

`this` means "this object". `this.name` is the field and plain `name` is the parameter. That way you can use the same name for both without mixing them up.

## Instance methods: what the object can do

A method written inside the class, **without** `static`, belongs to each object. It can use that object's fields directly. You call it with a dot, like `text.length()`.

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

Predict before you run: which three lines come out?

The same `area()` method gives different results depending on the object, because it uses that object's fields.

## private: protecting the data

If anyone can write `account.balance = -500`, the object can end up in a state that makes no sense. With `private` the field can only be touched from inside the class. From outside you use methods that check the rules.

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

Predict before you run: what balance is left?

A method like `getBalance()`, which only returns a field, is called a **getter**.

## At last: static and public class Main

Now the mold makes complete sense:

- **static** means "of the class, not of each object". A `static` method can be called without creating any object. That's why `main` is `static`: Java calls it at startup, when no object exists yet. And that's why, in unit 6, your methods had `static`: you called them from `main` without creating a `Main`. The methods in this unit don't have it because each one works with the fields of one particular object.
- **public** means "visible from outside". `main` is `public` so Java can call it.
- **public class Main**: a file can only have one `public` class, and the file must be named after it, `Main.java`. That's why your new classes go without `public`.

## Common errors

Calling the constructor without the data it asks for:

```
Main.java:3: error: constructor Dog in class Dog cannot be applied to given types;
        Dog d = new Dog();
                ^
  required: String
  found:    no arguments
  reason: actual and formal argument lists differ in length
```

The constructor asks for a `String` (`required`) and you gave it nothing (`found`). Once you write a constructor with parameters, `new Dog()` without data no longer exists.

Touching a `private` field from outside:

```
Main.java:4: error: name has private access in Dog
        System.out.println(d.name);
                            ^
```

Use a getter, like `d.getName()`, or remove `private` if it really doesn't need protecting.

Putting `public` on a second class:

```
Main.java:7: error: class Dog is public, should be declared in a file named Dog.java
public class Dog {
       ^
```

Only `Main` has `public`. Delete `public` before `class Dog`.

## New words

- **Class**: a mold that defines the fields and methods of a kind of object.
- **Object**: a concrete thing created with `new` from a class.
- **Field**: a variable that each object has.
- **Constructor**: a method named like the class that prepares the object on `new`.
- **this**: the object being worked on.
- **Instance method**: a method without `static` that uses the object's fields.
- **private**: only reachable from inside the class.
- **Getter**: a method that returns the value of a field.
- **static**: of the class, not of an object; called without creating objects.
