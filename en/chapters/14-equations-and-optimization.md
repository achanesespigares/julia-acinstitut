---
title: Equations and optimization
subtitle: "When there is no formula, you search: a little closer on each pass"
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Probability and simulation* you answered “how much?” questions by repeating an experiment many times: the proportion of sixes, the passes in a bell of grades. Simulation gives an approximate number, and with more rolls it gets closer.

In *Linear algebra* you solved systems of equations with a slash, `A \ b`. But those equations were lines. With a curve, the backslash no longer works.

## The question

How does Julia solve an equation that has no simple formula, such as `x³ − x − 2 = 0`? How does it find the value that makes a quantity as large as possible, such as the volume of a box? And how does it know when it has finished?

## The idea

For almost all equations there is no formula that gives the solution. What there are is **numerical methods**: you start from an approximation and, pass by pass, you improve it. They are loops like the ones in *Deciding and repeating*, with a condition that says when to stop.

This chapter builds three. **Bisection** traps the solution in an interval and cuts it in half again and again. **Newton's method** follows the tangent to the curve and gets close much faster. And **golden-section search** shrinks an interval around the maximum of a function, which is what an **optimization** problem asks for.

All three are Julia functions that you write yourself, with a `while` inside. The packages professionals use, Roots and Optim, do the same with more refined methods; they are in the “In depth” section.

:::{important} A numerical method gives an approximation
A numerical method doesn't give the exact solution: it gives an approximation, as good as you ask for and as `Float64` allows. That is why it always has a **tolerance**, the error you accept, and the condition of the loop is “keep going while the error could be larger than the tolerance”. Without that condition, the loop would never end.
:::

## Building it

### 1 · Cutting in half

:::{tip} Predict
The interval starts out going from 1 to 2, with a width of 1, and each pass cuts it in half. How many passes do you need for it to measure less than 0.001?
:::

```{code-cell} julia
f(x) = x^2 - 2
a = 1.0
b = 2.0
steps = 0
while b - a > 0.001
    m = (a + b) / 2
    if f(a) * f(m) <= 0
        b = m
    else
        a = m
    end
    steps += 1
end
println(steps, " steps: the root is between ", a, " and ", b)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/14-equations-and-optimization-1.json","config":{"columnas":["a","b","m"],"etiqueta":"bisection","fila_en":"fin_iteracion","idea":"If f changes sign between a and b, there is a root in between. You look at the midpoint m and keep the half where f still changes sign. On each pass, the interval gets half as wide.","titulo":"Trapping the square root of 2"}}
```

The root of `x² − 2 = 0` is `√2`. `f(1)` is −1 and `f(2)` is 2: since the function is continuous and changes sign, it has to go through 0 at some point between 1 and 2. This is **Bolzano's theorem**, a special case of what US textbooks call the intermediate value theorem.

On each pass, `m` is the midpoint. If `f(a)` and `f(m)` have different signs, their product is negative and the root is between `a` and `m`: the interval keeps that half (`b = m`). If not, it is in the other one (`a = m`). In the table you can see how `a` and `b` close in from both sides.

It took 10 passes, because 2¹⁰ = 1024: each pass divides the error by two, and ten divisions take it from 1 to less than one thousandth. The root is between `1.4140625` and `1.4150390625`; `√2` is 1.41421356…

### 2 · A function that solves equations

:::{tip} Predict
At 2 and 3, `g(x) = x³ − x − 2` is 4 and 22: it doesn't change sign. What will `bisection(g, 2, 3)` do?
:::

```{code-cell} julia
function bisection(f, a, b; tol = 0.0001)
    f(a) * f(b) <= 0 || error("f doesn't change sign between $a and $b")
    while b - a > tol
        m = (a + b) / 2
        if f(a) * f(m) <= 0
            b = m
        else
            a = m
        end
    end
    return (a + b) / 2
end
g(x) = x^3 - x - 2
r = bisection(g, 1, 2)
g(r)
bisection(g, 2, 3)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/14-equations-and-optimization-2.json","config":{"etiqueta":"functions that receive functions","idea":"bisection receives the function f as one more argument, like count or filter in Functions. The tolerance is a keyword argument. If f doesn't change sign, error() stops the program with a message.","titulo":"A function that solves equations"}}
```

`bisection` receives the function of the equation, `f`, as one more argument, just like `count` or `filter` in *Functions*. That is why it works for any equation: the one in this chapter is `x³ − x − 2 = 0`, which has no simple formula.

The first line checks that `f` changes sign. `condition || error(…)` is the short “or” from *Deciding and repeating*: if the condition is `true`, it does nothing else; if it is `false`, it runs `error`, which stops the program with an `ErrorException` and the message you give it. A clear error is better than an answer that makes no sense.

With the tolerance of 0.0001, `bisection(g, 1, 2)` gives `1.521392822265625` after 14 passes. `g(r)` is not 0 but `7.795631350404619e-5`: `r` is an approximation, less than one ten-thousandth away from the root. And `bisection(g, 2, 3)` doesn't search for anything: between 2 and 3, `g` doesn't change sign, and the error says so.

### 3 · Newton: following the tangent

:::{tip} Predict
Newton starts at `x = 1.0`. After 5 passes, how many digits of `√2` will be right?
:::

```{code-cell} julia
f(x) = x^2 - 2
df(x) = 2x
x = 1.0
for pass in 1:5
    x = x - f(x) / df(x)
    println(pass, ": ", x)
end
x == sqrt(2)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/14-equations-and-optimization-3.json","config":{"columnas":["pass","x"],"etiqueta":"Newton's method","fila_en":"fin_iteracion","idea":"Newton replaces the curve with its tangent at x and jumps to the point where the tangent crosses the axis: x − f(x)/f'(x). Close to the root, the number of correct digits doubles on each pass.","titulo":"The square root of 2, Newton's way"}}
```

Newton's idea is to replace the curve with its tangent, which is a line, and solve the line. The tangent at `x` crosses the axis at `x − f(x)/f'(x)`, and that point is usually much closer to the root. That is why you need the derivative: `df(x) = 2x` is the derivative of `x² − 2`.

The number of correct digits goes 1, 3 (`1.4166…`), 6 (`1.41421568…`), 12 (`1.41421356237468…`) and, on the fifth pass, all of them: `1.4142135623730951`. Close to the root, each pass **doubles** the correct digits. Bisection needs a little more than three passes for each new digit.

The last line compares it with `sqrt(2)` and gives `true`: five passes of Newton give exactly the same `Float64` as Julia's square root. There is nothing better to find: it is the `Float64` closest to `√2`.

### 4 · The maximum, looking at a table

:::{tip} Predict
From a 20 × 20 cm sheet of cardboard, you cut four squares of side `x` out of the corners and fold up the sides to make a box. Which `x` in the table gives the largest box?
:::

```{code-cell} julia
V(x) = x * (20 - 2x)^2
xs = 0:0.5:10
vol = V.(xs)
best, i = findmax(vol)
xs[i]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/14-equations-and-optimization-4.json","config":{"etiqueta":"findmax","idea":"With the dot, V.(xs) calculates the volume for each x in the table. findmax gives the largest value and its position, and with the position you read the x that gives it.","titulo":"The largest box, in a table"}}
```

The box has height `x` and a base with sides of `20 − 2x`, so its volume is `V(x) = x · (20 − 2x)²`. If `x` is small, the box is flat; if it is almost 10, the base disappears. In between there is a maximum, and that is an **optimization** problem: finding the `x` that makes `V` as large as possible.

`V.(xs)` calculates the volume for each `x` from 0 to 10, in steps of a half: 21 values. `findmax(vol)` gives two things, the largest value and its position, `(591.5, 8)`, and `best, i = …` unpacks them into two variables, like the tuples in *Tuples and dictionaries*. Position 8 of `xs` is `3.5`.

But 3.5 is only the best one in the table. The real maximum is at `x = 10/3 ≈ 3.333`, with a volume of 16,000/27 ≈ 592.59 cm³, between two points of the table. A finer table would get closer, but it would calculate a huge number of volumes you don't need.

### 5 · The maximum, closing in

:::{tip} Predict
Golden-section search ends with `x` close to 10/3. Which will be closer to its exact value: `x` or the volume `V(x)`?
:::

```{code-cell} julia
V(x) = x * (20 - 2x)^2
function golden_max(f, a, b; tol = 0.0001)
    r = (sqrt(5) - 1) / 2
    while b - a > tol
        c = b - r * (b - a)
        d = a + r * (b - a)
        if f(c) > f(d)
            b = d
        else
            a = c
        end
    end
    return (a + b) / 2
end
x = golden_max(V, 0, 10)
V(x)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/14-equations-and-optimization-5.json","config":{"etiqueta":"golden section","idea":"You look at two points inside, c and d. If f(c) is larger, the maximum can't be to the right of d, and that piece is discarded; if not, the piece to the left of c is discarded. On each pass, the interval shrinks to 0.618 times what it measured.","titulo":"The largest box, for real"}}
```

Golden-section search does with the maximum what bisection did with the root: trap it in a smaller and smaller interval. It looks at two points inside, `c` and `d`. If `f(c) > f(d)`, the maximum can't be to the right of `d` (the function would go up, down and up again), so that piece is discarded. If not, the piece to the left of `c` is discarded.

`r = (√5 − 1)/2 ≈ 0.618` is the golden proportion, the one in “beautiful” rectangles. On each pass, the interval shrinks to 0.618 times what it measured: it takes 24 passes to go from 10 to less than 0.0001. The result is `x = 3.3333494081261312`.

`x` gets 5 digits of 10/3 right. But `V(x)`, `592.5925925822567`, gets 10 digits of the exact volume right, 592.5925925925926. Close to the maximum, the curve is almost flat: moving a little to one side or the other hardly changes the volume. That is why you find the maximum of `V` very accurately, and the `x` that gives it much less accurately.

::::{div}
:class: afondo
### 6 · How precise you can get

**The limit of `Float64`.** If in section 1 you ask for a tolerance of `1e-20`, the loop never ends. Around 1.41, two consecutive `Float64` numbers are 2.2 · 10⁻¹⁶ apart: `a` and `b` end up being neighbors, the midpoint `(a + b) / 2` is again `a` or `b`, and the interval no longer shrinks. A safe bisection stops when that happens (`m == a || m == b`). Taken all the way, the one in this chapter makes 52 passes and ends between `1.414213562373095` and `1.4142135623730951`, two neighboring `Float64` numbers. There is no more precision to be had.

**Newton can fail.** With `h(x) = x³ − 2x + 2`, starting at `x = 0`, Newton jumps to 1, then to 0, then to 1 again… and never gets out of there. And if the derivative is 0, it divides by zero. Bisection, on the other hand, always gets there if there is a change of sign; it is just slower. That is why good methods combine the two: Newton (or something similar) when it is going well, bisection when it isn't.

**Why 0.618.** The real golden-section search calculates only one new point on each pass, not two. With the ratio `r`, which satisfies `r² = 1 − r`, one of the points from the previous pass falls exactly where one of the points of the next pass should go, and its value is used again. The one in this chapter calculates both so that it is easier to read: 48 calls to `V` instead of about 25.

**What professionals use.** The **Roots** package solves equations: `find_zero(g, (1, 2))` gives `1.5213797068045676`, with `g(r) == 0.0` exactly, and `find_zero(g, 1.5)` does the same starting from a point. The **Optim** package looks for minimums: for the maximum of the box, you minimize `-V`, with `optimize(x -> -V(x), 0, 10)`. It uses Brent's method, which mixes the golden section with parabolas, and it found `3.333333308782097` in 10 passes and 11 calls to the function. Checked with Roots 3.0.14 and Optim 2.3.2.

**The derivative, without writing it.** Newton needs `f'(x)`, and it is easy to make a mistake when you write it by hand. The **ForwardDiff** package calculates it by itself, exactly and with no extra rounding: `ForwardDiff.derivative(g, 1.5)` gives `5.75`, which is `3 · 1.5² − 1`. With it, starting at 1.5, Newton reaches the root of `g` in 4 passes.

**And in the lab.** The five programs in this chapter work in the lab, with the same numbers, because they only use additions, subtractions, multiplications, divisions and `sqrt`, which give the same result on any computer. For `exp`, `log`, `sin`, `cos` and powers, the lab has copies of Julia's algorithms, so that it doesn't make up the last digit: with the browser's functions, `exp` differed from Julia one time in ten. `tan`, `sinh`, `asin` and the like aren't there yet, and the lab sends you to the cloud for them. Roots, Optim and ForwardDiff are in the cloud, which has the complete Julia.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python (SciPy) | R |
|---|---|---|---|
| Root in an interval | `find_zero(f, (1, 2))` (Roots) | `brentq(f, 1, 2)` | `uniroot(f, c(1, 2))$root` |
| Root with Newton | `find_zero((f, df), 1.5, Roots.Newton())` | `newton(f, 1.5, fprime = df)` | (not built in) |
| Minimum in an interval | `optimize(f, 0, 10)` (Optim) | `minimize_scalar(f, bounds = (0, 10), method = "bounded")` | `optimize(f, c(0, 10))` |
| Maximum | minimize `-f` | minimize `-f` | `optimize(f, c(0, 10), maximum = TRUE)` |

Watch out for the default tolerances: the one for `uniroot` in R is about one ten-thousandth (`.Machine$double.eps^0.25`). With the equation from section 2, `uniroot(f, c(1, 2))$root` gives `1.5213860590522479`, with only five good digits, if you don't ask for anything else. Julia's `find_zero` reaches the limit of `Float64`, and SciPy's `brentq` gets to about twelve decimal places (`xtol = 2e-12`).
:::

## Connections

- The methods are `while` loops with a condition for stopping, like the ones in *Deciding and repeating*, and the table with one row per pass is the same as there.
- `bisection(f, a, b)` receives a function as an argument, like `count(f, v)` in *Functions*; `tol = 0.0001` is a keyword argument.
- `best, i = findmax(vol)` unpacks a tuple into two variables, as in *Tuples and dictionaries*.
- `V.(xs)` is the dot from *Indexing, filters and the dot*, applied to a function of your own.
- The limit of bisection, two neighboring `Float64` numbers, is the floating point from *Julia as a calculator*.
- Solving `A \ b` in *Linear algebra* meant finding the point where lines cross; here, it is the point where a curve crosses the axis.

## What is still missing

All the equations in this chapter were looking for a **number**: the `x` that makes `f(x) = 0`. But many laws of physics and biology say how something **changes**: coffee cools faster the hotter it is; a population grows in proportion to its size. There the unknown isn't a number but a whole function, the temperature at each instant. That is the next chapter, *Differential equations*.

## Exercises

1. **The square root of 3.** Adapt section 1 to find `√3` with bisection, starting between 1 and 2. How many passes do you need for a tolerance of 0.001? Why is it the same number as for `√2`?

2. **Another equation.** Use `bisection` to solve `x³ = 10`, that is, `x³ − 10 = 0`, between 2 and 3. Compare the result with `cbrt(10)`.

3. **Newton for the square root of 5.** Adapt section 3 to `f(x) = x² − 5`. Start at `x = 2.0`. On which pass does it match `sqrt(5)`?

4. **Predict.** What does the last line print?

   ```julia
   function bisection(f, a, b; tol = 0.0001)
       f(a) * f(b) <= 0 || error("f doesn't change sign between $a and $b")
       return "there is a change of sign"
   end
   bisection(x -> x^2 - 2, -2, 2)
   ```

5. **The 30 cm box.** Repeat sections 4 and 5 with a 30 × 30 cm sheet of cardboard: `V(x) = x * (30 - 2x)^2`, with `x` between 0 and 15. Where is the maximum? Can you see any relationship with the one for 20 cm?

6. **The golden ratio.** The equation `x² = x + 1` has a positive root between 1 and 2. Find it with bisection and compare it with `(1 + sqrt(5)) / 2`. How is it related to the `r` in section 5?

::::{div}
:class: afondo
7. **All the way.** Write a bisection that stops when the midpoint is equal to `a` or to `b`, and count the passes for `x² − 2` between 1 and 2. What is special about `a` and `b` at the end? (Hint: `nextfloat(a) == b`.)

8. **Newton that never arrives.** In the cloud or on your computer, apply Newton to `h(x) = x³ − 2x + 2`, with `dh(x) = 3x^2 - 2`, starting at `x = 0.0`, and print the first six passes. Then start at `x = -2.0`. What changes? Check the root with `find_zero(h, (-2, -1))` from the Roots package.
::::

## Answers

1. All you need to do is change the function to `f(x) = x^2 - 3`. It takes 10 passes again: bisection doesn't look at the function to decide how many, only at the width of the interval, which starts at 1 and is cut in half until it goes below 0.001. The root is between `1.7314453125` and `1.732421875`; `√3` is 1.7320508…
2. `bisection(x -> x^3 - 10, 2, 3)` gives `2.154449462890625`, and `cbrt(10)` is `2.154434690031884`. The difference, 0.000015, is smaller than the tolerance of 0.0001, which is all that bisection promises.
3. The passes give `2.25`, `2.236111111111111`, `2.236067977915804`, `2.23606797749979` and `2.23606797749979`. From the fourth pass on, `x == sqrt(5)` gives `true`: starting at 2, closer to the root than the 1 in section 3, saves one pass.
4. It doesn't get to print anything: you get the error `f doesn't change sign between -2 and 2`. `f(-2)` and `f(2)` are both 2, and their product, 4, is not less than or equal to 0. Be careful: the equation does have roots between −2 and 2 (`±√2`), but there are two of them, and the two changes of sign cancel out. Bisection needs `f(a)` and `f(b)` to have different signs, and here they don't.
5. In the table from 0 to 15, in steps of a half, the winner is `x = 5.0`, with 2000 cm³ (`findmax` gives `(2000.0, 11)`), which this time is the exact maximum. Golden-section search gives `x = 4.999996482079008` and `V(x) = 1999.9999999992572`: once again, the volume is much closer to its exact value than `x`. In both cases, the maximum is at one sixth of the side of the sheet: 20/6 = 10/3 and 30/6 = 5.
6. `bisection(x -> x^2 - x - 1, 1, 2)` gives `1.618011474609375`, close to `(1 + sqrt(5)) / 2 = 1.618033988749895`, the golden ratio φ. The `r` in section 5 is `φ − 1 = 1/φ ≈ 0.618`: it is the same proportion.

::::{div}
:class: afondo
7. It makes 52 passes and ends with `a = 1.414213562373095` and `b = 1.4142135623730951`. They are two neighboring `Float64` numbers: `nextfloat(a) == b` gives `true`, and between them there is no other number that Julia can store. `sqrt(2)` is `b`.
8. Starting at 0, the passes give `1.0`, `0.0`, `1.0`, `0.0`, `1.0`, `0.0`: Newton jumps between 0 and 1 forever. Starting at −2, on the other hand, it gives `-1.8`, `-1.7699481865284974`, `-1.769292662905941`… and on the fifth pass it reaches `-1.7692923542386314`, the same root that `find_zero(h, (-2, -1))` gives. The starting point decides everything.
::::
