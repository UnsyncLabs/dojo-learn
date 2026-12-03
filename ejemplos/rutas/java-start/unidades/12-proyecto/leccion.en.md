<!-- Copyright Joshua Garcia Nieves (Y0shm4st3r)
Escrito con Codex (gpt-6.2-sol)
SPDX-License-Identifier: MIT -->

# Final project: grade report

A teacher records one exam per line. Each line has a student's name and a score from 0 to 100. A student can take several exams, so the same name can appear again. Your program will turn those lines into a grade report. The first line of input tells the program how many exam lines to read.

## Decide what to keep

Start with one student. To compute an average, you need two integers: the sum of the scores and the number of exams. Add each new score to the sum and increase the count by one. Dividing two integers drops the fractional part, so 179 divided by 2 gives 89. The letter grade comes from that whole-number average. Use `A` from 90, `B` from 75, `C` from 50 and `F` for lower scores.

Now give each student their own `Totals` object. Put those objects in a `TreeMap`. A student's name is the key and the object with their sum and count is the value. On the first exam for a name, create an object. On later exams, retrieve the same object so its earlier scores still count.

## Build it in four steps

1. Convert one score to a letter with a method.
2. Read several scores for one student and print their average.
3. Read names and scores. Print one line per student with their name and average. The map visits names in alphabetical order.
4. Add letters and two summary lines. `best NAME` names the student with the highest average. In a tie, use the first name alphabetically. `passed X of Y` counts students with an average of at least 50 out of all students.

Run a small test after each step. For step 3, repeat a name and check that the two scores contribute to one output line. Once that works, you can focus on the summary in step 4.

## Try the full report

This example gives the scanner text that follows the input format. To read what the user enters in the challenges, create it with `new Scanner(System.in)`.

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

Predict before you run: what is `zoe`'s average? Which name wins the tie?

```text
ana 88 B
leo 88 B
zoe 70 C
best ana
passed 3 of 3
```

Start `bestAverage` at -1, below every valid average. The loop visits `ana` before `leo`. When it sees the second 88, the comparison `>` is false, so `bestName` stays `ana`. At the end, `byName.size()` is the number of distinct students. There are four exams here and three students.

## Common errors

If you read a score as text and pass `"x"` to `Integer.parseInt`, Java reports:

```text
Exception in thread "main" java.lang.NumberFormatException: For input string: "x"
```

Check the input when you see this message. For a program that must accept messy data, catch the exception as in unit 10 and check that each parsed score is in range. The challenges give you valid input.

Another mistake is replacing the object for a name on every exam. Then only the last score survives. To spot it, give one student scores of 89 and 90. You should get 89, with letter `B`.

## New words

- **Report**. Output that organizes the results, here a row per student and two summary lines.
- **Summary**. A short result about all the data, like the number of students who passed.
- **Tie**. Two or more students share the best average. Here the first name alphabetically wins.
