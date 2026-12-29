---
title: Deciding and repeating
subtitle: if to choose, for and while to repeat, and break and continue to get out in time
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

When you grade a pile of exams, you do the same with each one: you look at the grade and decide what to write on the report card. 9 or more, excellent; 7 or more, good; and so on. You do the same again and again until the pile runs out. And sometimes you stop earlier, for example when you find the exam you were looking for.

## The question

How do you tell Julia to do one thing or another depending on a value? And how do you repeat a job with each element of a vector, or until a condition is met?

## The idea

Three words are enough:

- **`if`** chooses: it runs a block only if a condition is `true`. With `elseif` and `else` you chain alternatives, and **the first one** that is met wins.
- **`for`** repeats a block **once for each element**: `for grade in grades` makes one pass with each grade.
- **`while`** repeats a block **as long as** a condition is `true`. It is useful when you don't know how many passes you need.

All the blocks finish with `end`. Inside a loop, `break` leaves the loop on the spot and `continue` jumps to the next pass.

:::{important} The condition has to be `true` or `false`
An `if` or a `while` needs **a single** `Bool` value. With a vector of `true` and `false` they don't know what to do:

```julia
grades = [9.0, 6.5, 4.0]
if grades .>= 5         # TypeError: non-boolean (BitVector) used in boolean context
```

To ask about all the boxes, use a mask as in the previous chapter (`grades[grades .>= 5]`), or `all(grades .>= 5)` and `any(grades .>= 5)`. To decide box by box, go through the vector with a `for`.
:::

## Building it

### 1 · Deciding with if

:::{tip} Predict
The grade is 7.5. How many conditions does Julia check before it decides?
:::

```{code-cell} julia
grade = 7.5
if grade >= 9
    text = "excellent"
elseif grade >= 7
    text = "good"
elseif grade >= 5
    text = "pass"
else
    text = "fail"
end
status = grade >= 5 ? "passed" : "not passed"
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/04-deciding-and-repeating-1.json","config":{"etiqueta":"if · elseif · else","idea":"Julia checks the conditions from top to bottom. As soon as one is true, it runs its block and skips all the others, without looking at them.","titulo":"The first one that is met wins"}}
```

Julia checks `grade >= 9`, which is `false`, and moves on to the next one. `grade >= 7` is `true`: it runs `text = "good"` and jumps straight past the `end`. It doesn't even look at the last two branches. That is why the order matters: if the first question were `grade >= 5`, a 9.5 would stay at “pass”.

Notice that `text` still exists after the `end`. An `if` doesn't create a space of its own for its variables: whatever is assigned inside stays there afterward.

The last line is the short form of an `if` with two branches, the **ternary operator**: `condition ? value_if_true : value_if_false`. It reads “does the grade reach 5? Then "passed"; if not, "not passed"”. It works well for choosing a value; for blocks of several lines, the full `if` is better.

### 2 · Repeating with for

:::{tip} Predict
What will `num_passed` and `total` be at the end? Follow the table below, pass by pass.
:::

```{code-cell} julia
grades = [9.0, 6.5, 4.0, 7.5, 3.0]
num_passed = 0
total = 0.0
for grade in grades
    if grade >= 5
        num_passed += 1
        total += grade
    end
end
average = total / num_passed
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/04-deciding-and-repeating-2.json","config":{"columnas":["grade","num_passed","total"],"etiqueta":"for · running totals","fila_en":"fin_iteracion","idea":"grade takes each box of grades, one after another. num_passed and total are created before the loop and keep growing: each pass starts from what the previous one left.","titulo":"One pass for each grade"}}
```

On each pass, `grade` has the value of a different box: 9.0, 6.5, 4.0, 7.5 and 3.0. Inside, the `if` decides whether that grade counts. The table shows the state at the end of each pass: nothing changes on the third and the fifth, because 4.0 and 3.0 don't get through the `if`.

`num_passed` and `total` are **running totals**: they are created before the loop with their initial value (0 and 0.0), and each pass adds something to them. `num_passed += 1` is the short form of `num_passed = num_passed + 1`. At the end there are 3 passing grades that add up to 23.0, and an average of 7.666666666666667.

`grade` is a **local** variable of the loop: it is created on each pass and disappears when the `for` ends. If you type `grade` afterward, Julia answers that it doesn't exist.

:::{note} A loop or a mask?
What you have just done with a `for` can be written with the masks from the previous chapter: `count(grades .>= 5)` and `sum(grades[grades .>= 5])`. In R or in Python people usually prefer the version with a mask, because their loops are slow. In Julia, once the code is inside a function (the next chapter), loops are as fast as operations with the dot: choose whichever is easier to read.
:::

### 3 · Going through two vectors at once

```{code-cell} julia
students = ["Ana", "Biel", "Carla"]
grades = [9.0, 4.0, 7.5]
for (name, grade) in zip(students, grades)
    if grade >= 5
        println(name, ": passed with ", grade)
    else
        println(name, ": failed")
    end
end
for (i, grade) in enumerate(grades)
    println(i, ". ", grade)
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/04-deciding-and-repeating-3.json","config":{"etiqueta":"for · pairs","idea":"zip joins the two vectors box by box: each pass gets a pair (name, grade). enumerate does the same with the position: you get (1, 9.0), (2, 4.0)…","titulo":"zip and enumerate"}}
```

`zip(students, grades)` makes pairs: first `("Ana", 9.0)`, then `("Biel", 4.0)` and finally `("Carla", 7.5)`. When you write `for (name, grade) in …`, Julia splits each pair into two variables. It is like closing a zipper, which is where the name *zip* comes from.

`enumerate(grades)` gives pairs with the position first: `(1, 9.0)`, `(2, 4.0)`, `(3, 7.5)`. It is useful when you need to know which box you are in. Another way to get the position is to go through the indices, `for i in eachindex(grades)`, and read `grades[i]` inside.

### 4 · Repeating as long as it takes

:::{tip} Predict
You save 15 euros each week and want to reach 100. How many weeks do you need? And how much will you have saved at the end, exactly?
:::

```{code-cell} julia
savings = 0
weeks = 0
while savings < 100
    savings += 15
    weeks += 1
end
weeks
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/04-deciding-and-repeating-4.json","config":{"columnas":["weeks","savings"],"etiqueta":"while","fila_en":"fin_iteracion","idea":"Before each pass, Julia checks savings < 100 again. On the pass where savings reaches 105, the condition becomes false and the loop ends.","titulo":"While there is some way to go"}}
```

Here there is no vector to go through: you don't know in advance how many passes you need. `while` checks the condition **before** each pass. After the sixth week there are 90 euros, which is less than 100, so it goes around again. After the seventh there are 105, the condition is `false` and the loop ends: 7 weeks and 105 euros, not 100.

A `while` needs something to change inside the loop so that the condition ends up being `false`. If you forget `savings += 15`, the condition is `true` forever and the program never ends. In the REPL you stop it with <kbd>Ctrl</kbd>+<kbd>C</kbd>.

### 5 · Leaving early: break and continue

:::{tip} Predict
A −1 means “absent from the exam”. Which box will the program print?
:::

```{code-cell} julia
grades = [9.0, -1.0, 6.5, 4.0, 3.0]
for i in eachindex(grades)
    if grades[i] < 0
        continue
    end
    if grades[i] < 5
        println("First failing grade: box ", i)
        break
    end
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/04-deciding-and-repeating-5.json","config":{"etiqueta":"continue · break","idea":"continue leaves the pass halfway and goes on to the next one: the −1 doesn't count as a failing grade. break leaves the loop on the spot: nobody even looks at the 3.0 in box 5.","titulo":"Skipping and leaving"}}
```

Box 2 has a −1, which is less than 5. Without the `continue`, the program would say that the first failing grade is in box 2. The `continue` makes Julia drop that pass without reaching the second `if` and go on to box 3.

In box 4 we find the 4.0. The program prints the message and the `break` ends the loop: box 5 never gets looked at. Looking for “the first one that meets some condition” is the typical use of `break`. For this particular case Julia has a function, `findfirst`, which you will see later on.

::::{div}
:class: afondo
### 6 · A for is a while in disguise

Julia has no special way of going through each type of collection. Internally, every `for` becomes a `while` that calls the function `iterate`:

```julia
next = iterate(grades)            # (9.0, 2): the first element and where to go on from
while next !== nothing
    (grade, state) = next
    # … the body of the loop …
    next = iterate(grades, state)
end
```

`iterate` returns a pair (the element and a marker for going on), or `nothing` when there is nothing left. You can check it: `iterate([9.0, 4.0])` gives `(9.0, 2)` and `iterate(1:3, 3)` gives `nothing`. This is what `Meta.lower` shows if you give it a loop.

This has two consequences. The first: any type that defines `iterate` can be used in a `for`, including the ones you create. The second: a range doesn't need to store its numbers. `1:10^9` takes up 16 bytes, the start and the end, because `iterate` calculates each number when it is asked for.

### The same loop, inside a file

Write the program from section 2 in a file called `grades.jl` and run it with `julia grades.jl`. It fails:

```text
┌ Warning: Assignment to `num_passed` in soft scope is ambiguous because a global
│ variable by the same name exists: `num_passed` will be treated as a new local. …
ERROR: LoadError: UndefVarError: `num_passed` not defined in local scope
```

A loop creates its own space for variables. In the REPL, and in notebooks, Julia uses **soft scope**: if inside the loop you assign a variable that already exists outside, it understands that you mean that one. In a file it is stricter: the assignment creates a new **local** variable, which has no value when `num_passed += 1` tries to read it. The same happens with `julia -e`.

There are two ways to fix it. One is to say it explicitly with `global num_passed += 1`. The other, better one, is to put the code in a function, which is just what comes in the next chapter. This book, and its viewer, run the programs as the REPL does.

### && as a short if

Since `&&` only evaluates its right side if the left one is `true`, it is customary in Julia to write `grade >= 5 && println("passed")` instead of a one-line `if`. The same goes for `||`: `grade >= 0 || println("invalid grade")` only prints if the grade is negative.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Decide | `if … elseif … else … end` | `if …:` `elif …:` `else:` | `if (…) {…} else if (…) {…} else {…}` |
| Go through | `for x in v … end` | `for x in v:` | `for (x in v) {…}` |
| While | `while c … end` | `while c:` | `while (c) {…}` |
| Blocks are marked with | `end` | indentation | braces `{}` |
| `x` after the loop | doesn't exist | the last value | the last value |
| Choose a value | `c ? a : b` | `a if c else b` | `ifelse(c, a, b)` or `if (c) a else b` |

In Julia, indentation changes nothing, but people use it all the same because it makes the code easier to read. And the loop variable doesn't outlive the loop, unlike in Python and in R.
:::

## Connections

- The masks from the previous chapter and the loops from this one do the same job in two ways. In Julia, inside a function, you can choose without thinking about speed; you will see it with figures in the chapter *Performance*.
- `iterate` is the first example of an idea that runs all through Julia: the language is built on ordinary functions that you can extend. It will come back in *Multiple dispatch*.
- The scope of variables (what can be seen from where) is the way into the next chapter.

## What is still missing

You have already written the `if` that turns a grade into “good” or “fail”. But if tomorrow you need it in another program, or three times in this one, you will have to copy it whole. And if you change the cutoff for “good”, you will have to change it in every copy. You need to give that piece of code a name and use it whenever you need it. That is a **function**, and it is the subject of the next chapter, [Functions](05-functions.md).

## Exercises

1. **The order of the branches.** What is `text` at the end? What would you change to get the right answer?

   ```julia
   grade = 9.5
   if grade >= 5
       text = "pass"
   elseif grade >= 9
       text = "excellent"
   end
   ```

2. **Adding with a for.** Use a loop to calculate the sum of the numbers from 1 to 100, and then the sum of the even numbers from 2 to 100. Check the first one with `sum(1:100)`.

3. **The maximum by hand.** With `grades = [6.5, 9.0, 4.0, 9.5, 7.0]`, use a `for` to find the highest grade and its position, without using `maximum`. Compare your result with `findmax(grades)`.

4. **Doubling.** Starting at `x = 1`, how many times do you have to double `x` for it to go past 1000? Write it with a `while`. What is `x` at the end?

5. **The 7 times table.** Use a `for` to write the lines `7 × 1 = 7` to `7 × 10 = 70`. Hint: inside a string, `$(7i)` puts the value of `7i`.

6. **Predict.** What does Julia print on the last line? And Python or R, with the same program?

   ```julia
   for k in 1:3
   end
   k
   ```

::::{div}
:class: afondo
7. **Collatz.** Start with `n = 27`. While `n` is not 1: if it is even, divide it by 2 (`n ÷ 2`); if it is odd, change it to `3n + 1`. How many steps does it take to reach 1? What is the highest value `n` goes through? Nobody has proved that this ends for every number.

8. **The file that fails.** This program works in the REPL but fails with `julia total.jl`. Explain why and fix it in two ways.

   ```julia
   grades = [9.0, 6.5, 4.0]
   total = 0.0
   for grade in grades
       total += grade
   end
   println(total)
   ```
::::

## Answers

1. `text` is `"pass"`: the first condition is already `true`, and the second one never gets looked at. You have to ask about the more demanding case first: `if grade >= 9` … `elseif grade >= 5` ….
2. With `s = 0` and `for i in 1:100; s += i; end`, `s` is `5050`, the same as `sum(1:100)`. With `for i in 2:2:100`, `2550`.
3. One solution:

   ```julia
   best = grades[1]
   pos = 1
   for i in eachindex(grades)
       if grades[i] > best
           best = grades[i]
           pos = i
       end
   end
   ```

   It gives `best = 9.5` and `pos = 4`, the same as `findmax(grades)`, which returns `(9.5, 4)`.
4. With `c = 0` and `while x <= 1000; x *= 2; c += 1; end`: 10 times, and `x` is `1024`.
5. `for i in 1:10` and, inside, `println("7 × $i = $(7i)")`.
6. An error: ``UndefVarError: `k` not defined in `Main` ``. The `k` of the loop was local and disappeared with it. In Python and in R, `k` would still exist and would be 3.

::::{div}
:class: afondo
7. 111 steps, and the highest value is 9232. One way to write it: `while n != 1`, and inside `n = iseven(n) ? n ÷ 2 : 3n + 1`, `steps += 1` and `highest = max(highest, n)`.
8. In a file, Julia applies the stricter rule: `total += grade` creates a new local `total`, with no value, and Julia gives ``UndefVarError: `total` not defined in local scope``. Fixes: write `global total += grade` inside the loop, or wrap the program in a `let total = 0.0 … end` block (or, better, in a function). Both versions print `19.5`.
::::
