---
title: Julia as a calculator
subtitle: Expressions, names and the basic data types
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

Pocket calculators have a key few people notice, **M+**, which stores the result in memory so that you can get it back later with **MR**. It saves you from copying numbers by hand from one calculation to the next. But there is only one memory, and nothing tells you what is in it.

## The question

How do you store a result under a **name** that says what it is, so that you can use it later? And what kinds of things can you store, besides numbers?

## The idea

Julia reads **expressions** and evaluates them: you type `3 * 4` and Julia answers `12`. To store a result, you give it a name with the equals sign: `total = 3 * 4` reads “total gets 3 times 4”. From then on, `total` is 12 in any expression.

Each value also has a **type**, and Julia always keeps it with the value. `12` is a whole number (`Int64`), `12.0` is a decimal number (`Float64`), `"twelve"` is text (`String`) and `true` is a logical value (`Bool`). To us, `12` and `12.0` are the same number. To Julia they are two values of different types, and it shows that when it writes them.

:::{important} The name stores the value, not the calculation
`total = 3 * 4` stores the **result**, 12, not the formula. If you later change something that was used to calculate it, `total` knows nothing about it. In this, Julia is not like a spreadsheet.
:::

## Building it

### 1 · The operations

The operators are the usual ones. Integer division has its own: `÷` gives the quotient and `%` the remainder. You type the `÷` sign as `\div` followed by the Tab key, or you can use the function `div(7, 2)`.

```{code-cell} julia
7 + 2
7 / 2
7 ^ 2
7 ÷ 2
7 % 2
2 + 3 * 4 ^ 2
```

The answers are `9`, `3.5`, `49`, `3`, `1` and `50`. The last one follows the usual order: first the power (`4 ^ 2` = 16), then the product (`3 * 16` = 48) and finally the sum. If you want a different order, use parentheses: `(2 + 3) * 4` gives `20`.

Look at the division: `/` **always** gives a decimal, even when the division is exact. `7 / 7` gives `1.0`, not `1`. If you want a whole number, use `÷`: `7 ÷ 7` gives `1`.

Julia comes with the usual mathematical functions. You write their name, with the value in parentheses: `sqrt(16)` gives `4.0`, `abs(-4)` gives `4` and `exp(1)` gives `2.718281828459045`. To round, you say how many decimals you want: `round(3.14159, digits = 2)` gives `3.14`. `log(100)` is the natural logarithm; for another base, the base goes **first**: `log(10, 100)` gives `2.0`.

And something mathematicians will like: a number written right before a name multiplies it, as on the blackboard. If `x` is 3, `2x + 1` gives `7`.

### 2 · Giving a result a name

:::{tip} Predict
In the program below, the price changes from 40 to 50 on line 5. What is `final` on the last line: 34.0 or 42.5?
:::

```{code-cell} julia
price = 40
discount = 0.15
final = price * (1 - discount)
final
price = 50
final
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/01-calculator-1.json","config":{"columnas":["price","discount","final"],"etiqueta":"assignment · =","fila_en":"cada_linea","idea":"final is calculated once, on line 3, with the price at that moment. Changing price later does not recalculate final: Julia stored the number, not the formula.","titulo":"The name stores the value"}}
```

`final` is still 34.0. To make it use the new price, you have to run line 3 again. Look at line 4 too: if you write just a name, Julia shows its value in the console. That is how you look up a variable.

And look at the tags in the memory. `price` is an `Int64`, because 40 is a whole number. `discount` is a `Float64`. And `final` is a `Float64` too, which is why it is written `34.0` and not `34`: when you multiply a whole number by a decimal, Julia gives a decimal.

:::{note} What you see in the console
In the REPL, the window where you type Julia line by line, Julia shows the value of **every** line, assignments included. If the line ends in a semicolon, it doesn't. The viewers in the book only show the value of the lines that aren't assignments, as if all the assignments ended in a semicolon. That way, the console shows only what you asked to see.
:::

Names can contain letters, numbers, underscores and the `!` sign, and they can't start with a number or with `!`. Julia tells uppercase from lowercase: `Price` and `price` are two different variables. And the letters can come from any alphabet: `α = 0.05` is a valid name. You type it as `\alpha` followed by the Tab key, as in LaTeX. The constant `π` is already defined, and its value is just what you would expect.

### 3 · The basic types

Every value has a type, and `typeof()` tells you which. The basic ones are these:

| Type | Examples | What it's for |
|---|---|---|
| `Int64` | `17`, `-3`, `0` | whole numbers (integers) |
| `Float64` | `1.74`, `3.0`, `-0.5` | numbers with decimals (floating point) |
| `String` | `"Lucía"`, `"3"` | text, always in double quotes |
| `Char` | `'a'`, `'3'` | a single character, in single quotes |
| `Bool` | `true`, `false` | the result of a comparison |

The 64 in `Int64` and `Float64` is the number of bits each number takes up in memory. In the “In depth” section you will see what follows from that.

:::{tip} Predict
`parse(Float64, "3.5")` converts a string into a number. What do you think `parse(Float64, "hello")` will give: an error, a zero or something else?
:::

```{code-cell} julia
age = 17
height = 1.74
name = "Lucía"
adult = age >= 18
parse(Float64, "3.5")
x = tryparse(Float64, "hello")
parse(Float64, "hello")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/01-calculator-2.json","config":{"etiqueta":"types · conversion","idea":"Look at the tag on each variable: Int64, Float64, String, Bool. parse() converts a string into a number; if it can't, tryparse() returns nothing and parse() gives an error.","titulo":"Every value, with its type"}}
```

`parse(Float64, "3.5")` converts the string into a number without any trouble. With `"hello"` there are two ways to go. `tryparse()` tries and, if it can't, returns `nothing`, Julia's value for saying “there is nothing here”: look at `x` in the memory. `parse()`, on the other hand, refuses: it gives an **error** and the program stops on that line. Julia would rather stop than go on with a made-up number.

You can also convert between numbers, but Julia is just as strict. `trunc(Int, 3.9)` cuts off the decimals and gives `3`; `round(Int, 3.9)` rounds and gives `4`. But `Int(3.9)` gives an error, because 3.9 is not a whole number and Julia won't decide for you whether to cut or to round. `Int(3.0)` does work: it gives `3`. And in the other direction, `string(42)` gives the string `"42"`.

::::{div}
:class: afondo
### 4 · How Julia stores a number

Julia stores `Float64` numbers in **double-precision floating point**: 64 bits per number, the IEEE 754 standard that almost every language uses. About 15 or 16 significant digits fit in 64 bits, and many decimals that look simple, such as 0.1, have no exact representation in binary. That is why this happens:

```{code-cell} julia
a = 0.1 + 0.2
a == 0.3
a ≈ 0.3
1 / 0
0 / 0
1//10 + 2//10 == 3//10
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/01-calculator-3.json","config":{"etiqueta":"in depth · floating point","idea":"Julia writes a just as it is: 0.30000000000000004. That is why the comparison with == gives false. ≈ compares with a tolerance, and // fractions are exact.","titulo":"0.1 + 0.2 is not 0.3"}}
```

Julia doesn't hide the difference: it writes `0.30000000000000004`, because it always writes just enough digits for the exact number to be recovered. The practical lesson is **not to compare decimals with `==`**. To compare with a tolerance there is `≈` (you type `\approx` and Tab), which is the same as the function `isapprox()`.

If you need exact calculations with fractions, Julia has a type for them, `Rational`: `1//10` is the fraction one tenth, stored as two integers. `1//10 + 2//10` gives `3//10`, exactly.

There are also some special values worth telling apart:

- `Inf` and `-Inf`, infinity: `1 / 0` gives `Inf`. Julia doesn't stop with an error.
- `NaN` (*not a number*), an undefined result: `0 / 0` gives `NaN`. It isn't even equal to itself: `NaN == NaN` gives `false`.
- `missing`, a missing piece of data. It spreads to almost everything it touches: `missing + 1` is `missing`, and even `missing > 3` is `missing`, because the answer is unknown.

Integers have a limit too, and here Julia behaves differently from R and Python. The largest `Int64` is `typemax(Int64)`, 9,223,372,036,854,775,807. If you go past it, Julia **wraps around** without telling you: `typemax(Int64) + 1` gives `-9223372036854775808`, the smallest one. It is the price of speed: checking every addition would take time. That is why `10^19` gives a negative number. When you need them, `big()` switches to integers with no limit: `big(typemax(Int64)) + 1` gives `9223372036854775808`.
::::

:::{admonition} The same idea in three languages
:class: seealso
Storing a result and comparing decimals:

| | Julia | Python | R |
|---|---|---|---|
| Assign | `x = 0.1 + 0.2` | `x = 0.1 + 0.2` | `x <- 0.1 + 0.2` |
| Is it equal to 0.3? | `x == 0.3` gives `false` | `x == 0.3` gives `False` | `x == 0.3` gives `FALSE` |
| Compare with a tolerance | `x ≈ 0.3` | `math.isclose(x, 0.3)` | `isTRUE(all.equal(x, 0.3))` |
| What type is it? | `typeof(x)` gives `Float64` | `type(x)` gives `float` | `class(x)` gives `"numeric"` |

All three languages store decimals with the same standard, so the direct comparison fails in exactly the same way. What changes is how you write it, not what is underneath.
:::

## Connections

- **Types** are the heart of Julia. Here you have only seen the basic ones; in Part IV you will see that Julia chooses which code to run according to the type of each value, and that this is why it is so fast.
- The **logical** values that comparisons give will be the basis of filters and of decisions with `if`.
- `missing` will come back in data analysis: real data is full of gaps.

## What is still missing

So far, each name stores a single value. But the grades of a class, the temperatures of a month or the prices in a store are many values of the same type. Do we have to make up a name for each one? In the next chapter, [Vectors and ranges](02-vectors.md), the answer is no.

## Exercises

1. **The quotient and the remainder.** What do `7 ÷ 2` and `7 % 2` give? How would you use `%` to find out whether a number is even?

2. **The order of operations.** Predict and then check: `2 + 3 * 4 ^ 2`, `(2 + 3) * 4` and `-2^2`.

3. **Trace by hand.** What does the last line show?

   ```julia
   x = 5
   y = x * 2
   x = 1
   y
   ```

4. **The types.** What does `typeof()` return for each of these values: `3`, `3.0`, `"3"`, `'3'` and `3 > 2`?

5. **From km/h to m/s.** Store a speed of 72 km/h in one variable and, in another, calculate its value in meters per second. Why do you get `20.0` and not `20`?

6. **Converting without losing anything.** What do `Int(3.0)`, `trunc(Int, 3.9)`, `round(Int, 3.9)` and `Int(3.9)` give?

::::{div}
:class: afondo
7. **The root that doesn't come back.** What does `sqrt(2)^2 == 2` give? Write a comparison that does say they are equal.

8. **Wrapping around.** What does `2^64` give? And `2.0^64`? Explain the difference.
::::

## Answers

1. `3` and `1`. A number is even when the remainder of dividing it by 2 is 0: `n % 2 == 0`. Julia also comes with the function `iseven(n)`, which says the same thing.
2. `50` (first the power, then the product, finally the sum), `20` and `-4`. In `-2^2`, the power comes before the minus sign: it is `-(2^2)`.
3. `10`. `y` was calculated with the value `x` had on the second line. Changing `x` later doesn't recalculate it.
4. `Int64`, `Float64`, `String`, `Char` and `Bool`.
5. For example, `v_kmh = 72` and `v_ms = v_kmh * 1000 / 3600`, which gives `20.0`. You get a decimal because `/` always gives a `Float64`, even when the division is exact. With `v_kmh * 1000 ÷ 3600` you would get the integer `20`.
6. `3`, `3`, `4` and an error (`InexactError`). 3.9 is not a whole number, and `Int()` neither cuts nor rounds: that is what `trunc()` and `round()` are for.

::::{div}
:class: afondo
7. `false`, because `sqrt(2)` is not stored exactly, and squaring it gives `2.0000000000000004`. The comparison with a tolerance is `sqrt(2)^2 ≈ 2`, which gives `true`.
8. `2^64` gives `0`. Both numbers are `Int64`, and 2⁶⁴ doesn't fit in 64 bits: the calculation wraps around and what is left is 0. `2.0^64` is a `Float64`, which reaches much further (though with less precision), and it gives `1.8446744073709552e19`.
::::
