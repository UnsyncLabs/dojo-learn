<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Proyecto final: informe de notas

Una profesora apunta un examen por línea. Cada línea tiene el nombre del estudiante y una nota de 0 a 100. Un estudiante puede hacer varios exámenes, así que el mismo nombre puede aparecer otra vez. Tu programa convertirá esas líneas en un informe de notas. La primera línea de entrada indica cuántas líneas de exámenes hay que leer.

## Decide qué guardar

Empieza con un estudiante. Para calcular su media necesitas dos enteros: la suma de las notas y la cantidad de exámenes. Añade cada nota nueva a la suma y aumenta el contador en uno. Al dividir dos enteros se descarta la parte decimal, así que 179 entre 2 da 89. La letra sale de esa media entera. Usa `A` desde 90, `B` desde 75, `C` desde 50 y `F` para las notas más bajas.

Ahora dale a cada estudiante su propio objeto `Totals`. Guarda esos objetos en un `TreeMap`. El nombre del estudiante es la clave y el objeto con su suma y su contador es el valor. En el primer examen de un nombre, crea un objeto. En los siguientes, recupera el mismo objeto para que las notas anteriores sigan contando.

## Construye el informe en cuatro pasos

1. Convierte una nota en letra con un método.
2. Lee varias notas de un estudiante e imprime su media.
3. Lee los nombres y las notas. Imprime una línea por estudiante con su nombre y su media. El mapa recorre los nombres en orden alfabético.
4. Añade las letras y dos líneas de resumen. `best NAME` indica quién tiene la media más alta. Si hay empate, elige el primer nombre en orden alfabético. `passed X of Y` cuenta cuántos estudiantes tienen una media de 50 o más del total de estudiantes.

Haz una prueba pequeña después de cada paso. En el paso 3, repite un nombre y comprueba que sus dos notas contribuyen a una sola línea de salida. Cuando eso funcione, puedes concentrarte en el resumen del paso 4.

## Prueba el informe completo

Este ejemplo le da al lector un texto con el formato de entrada. Para leer lo que introduce el usuario en los retos, créalo con `new Scanner(System.in)`.

```java run
import java.util.Scanner;
import java.util.TreeMap;

public class Main {
    static char letterFor(int score) {
        if (score >= 90) {
            return 'A';
        }
        if (score >= 75) {
            return 'B';
        }
        if (score >= 50) {
            return 'C';
        }
        return 'F';
    }

    public static void main(String[] args) {
        Scanner input = new Scanner("4\nzoe 75\nleo 88\nzoe 65\nana 88");
        int exams = input.nextInt();
        TreeMap<String, Totals> byName = new TreeMap<>();

        for (int i = 0; i < exams; i++) {
            String name = input.next();
            int score = input.nextInt();
            if (!byName.containsKey(name)) {
                byName.put(name, new Totals());
            }
            byName.get(name).add(score);
        }

        String bestName = "";
        int bestAverage = -1;
        int passed = 0;

        for (String name : byName.keySet()) {
            int average = byName.get(name).average();
            System.out.println(name + " " + average + " " + letterFor(average));
            if (average > bestAverage) {
                bestName = name;
                bestAverage = average;
            }
            if (average >= 50) {
                passed++;
            }
        }

        System.out.println("best " + bestName);
        System.out.println("passed " + passed + " of " + byName.size());
    }
}

class Totals {
    private int sum;
    private int count;

    void add(int score) {
        sum += score;
        count++;
    }

    int average() {
        return sum / count;
    }
}
```

Predice antes de ejecutar: ¿qué media tiene `zoe`? ¿Qué nombre gana el empate?

```text
ana 88 B
leo 88 B
zoe 70 C
best ana
passed 3 of 3
```

Empieza con `bestAverage` en -1, por debajo de cualquier media válida. El bucle visita a `ana` antes que a `leo`. Al ver el segundo 88, la comparación `>` da falso, así que `bestName` sigue siendo `ana`. Al final, `byName.size()` es la cantidad de estudiantes distintos. Aquí hay cuatro exámenes y tres estudiantes.

## Errores típicos

Si lees una nota como texto y le pasas `"x"` a `Integer.parseInt`, Java muestra este mensaje:

```text
Exception in thread "main" java.lang.NumberFormatException: For input string: "x"
```

Cuando veas este mensaje, revisa la entrada. En un programa que debe aceptar datos con errores, atrapa la excepción como en la unidad 10 y comprueba que cada nota convertida esté dentro del rango. Los retos te dan una entrada válida.

Otro error es reemplazar el objeto de un nombre en cada examen. Así solo sobrevive la última nota. Para detectarlo, dale a un estudiante notas de 89 y 90. Debe salir 89, con la letra `B`.

## Palabras nuevas

- **Informe**. Salida que ordena los resultados, aquí una línea por estudiante y dos líneas de resumen.
- **Resumen**. Resultado breve sobre todos los datos, como la cantidad de estudiantes que aprobaron.
- **Empate**. Dos o más estudiantes tienen la misma media más alta. Aquí gana el primer nombre en orden alfabético.
