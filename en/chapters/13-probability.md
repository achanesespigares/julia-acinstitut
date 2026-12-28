---
title: Probability and simulation
subtitle: A computer's randomness is calculated, and that is why you can repeat it
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Plots* you drew data that you typed in yourself: three exams, six students. For a thousand grades, or for a die rolled ten thousand times, nobody types the data in by hand. You generate it.

You already know almost everything you need: a vector is created in one go, `count` counts, a `for` repeats and `plot` draws. The only piece missing is the one that rolls the die.

## The question

How does Julia roll a die? If it really is random, how can this book tell you which numbers you will get? And how many times do you have to roll the die before the sixes come up about once in every six rolls?

## The idea

`rand()` gives a random decimal between 0 and 1. `rand(1:6)` is a die: it picks an integer from 1 to 6, all with the same probability. `rand(1:6, 1000)` rolls the die a thousand times and gives a vector with the results. And `randn()` draws a number from the **bell curve**, the normal distribution: around 0, almost always between −2 and 2. `rand` and `randn` are always available in Julia, without loading anything.

But those numbers aren't really random. Julia **calculates** them: it keeps a hidden state, and each time you ask for a number, it works the number out from that state and then changes the state. Those numbers are called *pseudorandom*. They look random, but if the starting state is the same, so is the list of numbers.

You set the starting state with a **seed**: `Random.seed!(42)`. `Random` comes with Julia, like `LinearAlgebra`, and you load it with `using Random`.

:::{important} The same seed, the same numbers
After `Random.seed!(42)`, the first `rand()` is always `0.6293451231426089`, on any computer with Julia 1.13. Without a seed, Julia starts each session with a different state, taken from the operating system, and you get different numbers every time. In this book and in the lab, each program starts with the seed `1`, so, if you don't change it, you will always see the same numbers. Not on your computer: if you want to repeat a result, write `Random.seed!` at the beginning.
:::

## Building it

### 1 · Numbers that repeat

:::{tip} Predict
Line 6 sets the seed to 42 again. Will `c` be the same as `a`, the same as `b` or neither?
:::

```{code-cell} julia
using Random
Random.seed!(42)
a = rand()
b = rand()
die = rand(1:6)
Random.seed!(42)
c = rand()
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/13-probability-1.json","config":{"etiqueta":"rand · Random.seed!","idea":"rand() gives a decimal between 0 and 1, and rand(1:6) an integer from 1 to 6. Each number changes the generator's hidden state. Setting the same seed again starts the same list from the beginning.","titulo":"Randomness that repeats"}}
```

`Random.seed!(42)` isn't an assignment, so Julia shows what it returns: the random number generator, which is written `TaskLocalRNG()`. It is the one `rand` and `randn` use when you don't give them another.

`a` and `b` are different: each `rand()` draws a number and changes the state, and the next one comes from the new state. The same goes for `die`, a 3. But on line 6 the seed is 42 again, the state is once more what it was on line 2, and `c` is equal to `a`, down to the last decimal: `0.6293451231426089`.

`rand()` can give 0, but never 1: its numbers are in the interval `[0, 1)`, and any piece of that interval has the same probability as another of the same size. It is just as likely for `a` to land above 0.5 as below it.

### 2 · Many rolls at once

:::{tip} Predict
`rolls` is 12 rolls of a die. How many sixes do you expect? Would you be surprised to get 3?
:::

```{code-cell} julia
using Random
Random.seed!(2026)
rolls = rand(1:6, 12)
sixes = count(==(6), rolls)
coins = rand(["heads", "tails"], 5)
heads = count(==("heads"), coins)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/13-probability-2.json","config":{"etiqueta":"rand(1:6, n) · count","idea":"rand(1:6, 12) repeats the roll 12 times and gives a vector. rand of a vector picks one of its elements at random. ==(6) is a function that asks “is it equal to 6?”, and count counts how many say yes.","titulo":"Twelve rolls and five coins"}}
```

`rand(1:6, 12)` does the 12 rolls at once and stores them in a vector: `[4, 2, 4, 4, 1, 2, 5, 6, 3, 6, 2, 6]`. Each roll is independent of the ones before: the die doesn't remember what has come up.

`==(6)` is `==` with only one side written: a function that receives a number and answers whether it is equal to 6. `count` applies it to each box and counts the `true` values. It is the same as `count(rolls .== 6)` from *Indexing, filters and the dot*, without building the mask.

With 12 rolls, the expected number is 2 sixes, one in every six. We got 3. It isn't a mistake or a loaded die: with so few rolls, you get 3 sixes almost one time in five. The expected value is an average, not what comes up each time.

`rand` also picks from any vector: `rand(["heads", "tails"], 5)` tosses five coins. We got 3 heads and 2 tails.

### 3 · The more rolls, the closer

:::{tip} Predict
The loop rolls the die 10, 100, 1,000 and 10,000 times. In which case will the proportion of sixes be closest to 1/6 ≈ 0.1667?
:::

```{code-cell} julia
using Random
Random.seed!(1)
for n in [10, 100, 1000, 10000]
    rolls = rand(1:6, n)
    proportion = count(==(6), rolls) / n
    println(n, " rolls: ", proportion)
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/13-probability-3.json","config":{"columnas":["n","proportion"],"etiqueta":"the law of large numbers","fila_en":"fin_iteracion","idea":"With few rolls, the proportion of sixes jumps around a lot. With many, it gets close to 1/6. It is the law of large numbers: you can foresee what happens in the long run, even though you can't foresee each roll.","titulo":"The proportion of sixes"}}
```

With 10 rolls you get 0.1; with 100, 0.2, even further away. With 1,000 it is already 0.157, and with 10,000, 0.1652, one and a half thousandths away from 1/6. This is the **law of large numbers**: the proportion of times that something happens gets close to its probability when it is repeated many times.

It doesn't get close in an orderly way: from 10 to 100 rolls, the proportion moved away. What the law says is that the jumps get smaller and smaller. As a rule of thumb, to halve the error you need four times as many rolls.

This is how you do a **simulation**: instead of calculating a probability, you repeat the experiment many times and count. The 10,000 rolls of the last pass took 0.05 milliseconds on the computer this book was written on.

### 4 · The sum of two dice

:::{tip} Predict
You roll two dice a thousand times and count each sum, from 2 to 12. Which sum will come up most often?
:::

```{code-cell} julia
using Plots, Random
Random.seed!(7)
d1 = rand(1:6, 1000)
d2 = rand(1:6, 1000)
total = d1 .+ d2
times = [count(==(k), total) for k in 2:12]
bar(2:12, times, label = "1000 rolls", xlabel = "sum", ylabel = "times")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/13-probability-4.json","config":{"etiqueta":"bar","idea":"bar(x, y) draws one bar per piece of data, centered at x and with the height of y. The sum 7 comes up more than any other because there are more ways to get it: 1 + 6, 2 + 5, 3 + 4, 4 + 3, 5 + 2 and 6 + 1.","titulo":"The sum of two dice"}}
```

`d1 .+ d2` adds the rolls box by box: each box is one roll of the two dice. `[count(==(k), total) for k in 2:12]` is a **comprehension**, like the Caesar cipher in *Strings and characters*: it goes through the possible sums, from 2 to 12, counts how many times each one has come up and puts the results together in a vector. `times` is `[29, 43, 78, 119, 144, 179, 132, 107, 91, 56, 22]`.

`bar(2:12, times)` draws one **bar** per sum, centered at its value and as tall as the number of times it came up. Plots makes them 0.8 wide, so that there is a gap between one and the next, and the y axis starts at 0, where the bars begin.

The one that comes up most is 7: 179 times. It is no accident. Of the 36 possible pairs of two dice, 6 add up to 7 and only one adds up to 2 (1 + 1) or to 12 (6 + 6). With a thousand rolls, you expect 1000 · 6/36 ≈ 167 sevens and about 28 twos. The data tells the same story, give or take a little.

### 5 · A bell of grades

:::{tip} Predict
`grades` is 300 random grades, around 6. How many of them, more or less, will be passes (5 or more)?
:::

```{code-cell} julia
using Plots, Random
Random.seed!(3)
grades = 6 .+ 1.5 .* randn(300)
passes = count(>=(5), grades)
h = histogram(grades, bins = 0:11, label = "300 grades", xlabel = "grade")
h
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/13-probability-5.json","config":{"etiqueta":"randn · histogram","idea":"randn draws numbers from the bell curve. Multiplying by 1.5 makes it wider and adding 6 moves it. histogram splits the values into intervals and draws one bar per interval, as tall as the number of values that fall in it.","titulo":"300 grades in a bell"}}
```

`randn(300)` gives 300 numbers from the bell curve: its center is 0 and most of them are between −1 and 1. `1.5 .* randn(300)` makes it wider, and `6 .+ …` moves it to 6. The grades end up around 6, and about two out of three are between 4.5 and 7.5.

`histogram(grades, bins = 0:11)` does what you did by hand in section 4, but with decimals: it cuts the axis into intervals, from 0 to 1, from 1 to 2…, and **counts** how many grades fall in each one. Each interval includes its left edge but not its right one: a 5.0 counts in the one from 5 to 6. The bars touch each other, because the intervals leave no gaps between them.

226 out of 300 have passed, 75%. For this case the bell curve gives 74.8%, about 224 passes. But look at the last bar: there are 2 grades between 10 and 11. The bell curve doesn't know that grades stop at 10; a model is an approximation, and here you can see its seams.

::::{div}
:class: afondo
### 6 · Inside randomness

**The generator.** Julia's is called **Xoshiro256++**. Its state is four 64-bit numbers, 256 bits in all, and each new number comes from mixing them with additions, bit shifts and bit rotations. The list doesn't repeat until after 2²⁵⁶ − 1 numbers, a number with 78 digits. `Random.seed!(42)` doesn't put the 42 in the state: first it passes it through SHA-256, the function browsers use to check websites' certificates, so that two similar seeds give lists that look nothing like each other.

**From 64 bits to what you ask for.** Each time, the generator gives 64 bits. `rand()` keeps 53 of them, the ones that fit in a `Float64`, and divides them by 2⁵³: that is why you can get 0 and never 1. `rand(1:6)` isn't `x % 6 + 1`, which would make the first numbers a tiny bit more likely; it uses Lemire's method, which discards the few values that would cause that imbalance. And `randn` uses the **ziggurat**: it covers the bell with 256 rectangles and, almost always, the number falls in one of them on the first try.

**`rand(10)` isn't the same as calling `rand()` ten times.** With seed 1, the first `rand()` is `0.07336635446929285`, but `rand(10)` starts with `0.0491718221481211`. To fill a vector of 8 decimals or more, Julia creates 8 child generators from the generator and moves them forward at the same time, with the processor's SIMD instructions: it is faster, and it gives different numbers. `rand(3)` does match three calls to `rand()`. They are equally random; the only thing that changes is which ones come up.

**A seed isn't forever.** Julia's documentation warns that a new version (from 1.12 to 1.13, for example) may change the numbers of a seed, because of a fix or a speed improvement, like the change of generator in Julia 1.7. What it does guarantee is the distribution: a die will still be a die. All the numbers in this chapter are from Julia 1.13.

**It is no good for passwords.** Xoshiro is designed to be fast and to spread the numbers well, not to hold out against someone who tries to guess the next ones from a few of them. For passwords and for draws that matter, there is `RandomDevice()`, which asks the operating system for the numbers: `rand(RandomDevice(), 1:6)`.

**And in the lab.** The lab has the same generator and the same algorithms as Julia, so it gives the same numbers with the same seed. We checked it with 120 random programs with `rand`, `randn` and `Random.seed!`, and with 270 histograms, one by one against Julia: all of them the same. It understands `rand` and `randn` in the forms used in this chapter, `Random.seed!` with an integer, `bar`, `histogram` (with automatic `bins`, a number of bars or the edges), `var` and `std`. There is one limitation: Julia adds 16 decimals or more in an order that depends on the processor, and the lab only gives those sums (and `mean`, `var` and `std`, which add) when they are exact in any order; if not, it sends you to the cloud. That is why this chapter counts instead of averaging. `shuffle`, `randperm`, generators of your own such as `Xoshiro(42)` and the distributions from the Distributions package are in the cloud, which has the complete Julia.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python (NumPy) | R |
|---|---|---|---|
| A decimal between 0 and 1 | `rand()` | `rng.random()` | `runif(1)` |
| A die | `rand(1:6)` | `rng.integers(1, 7)` | `sample(1:6, 1)` |
| A thousand rolls | `rand(1:6, 1000)` | `rng.integers(1, 7, 1000)` | `sample(1:6, 1000, replace = TRUE)` |
| The bell curve | `randn(300)` | `rng.standard_normal(300)` | `rnorm(300)` |
| The seed | `Random.seed!(42)` | `rng = np.random.default_rng(42)` | `set.seed(42)` |
| A histogram | `histogram(x)` | `plt.hist(x)` | `hist(x)` |

Watch out for the ends: in NumPy, `rng.integers(1, 7)` doesn't include the 7, and in R, `sample` without `replace = TRUE` doesn't repeat values, so it is no good for rolling a die several times. And the same seed doesn't give the same numbers in the three languages: each one uses its own generator (NumPy, PCG64; R, Mersenne Twister).
:::

## Connections

- `rand(1:6, 1000)` creates a vector in one go, like `zeros` and the ranges from *Vectors and ranges*. And `d1 .+ d2` is the dot from *Indexing, filters and the dot*.
- `count(==(6), rolls)` is the `count(rolls .== 6)` of the masks, with a function instead of a mask.
- The simulation in section 3 is a `for` loop, like the ones in *Deciding and repeating*.
- `==(6)` is a function, like the ones in *Functions*: you can store it in a variable, `is6 = ==(6)`, and call it, `is6(4)`.
- `bar` and `histogram` make a plot, a value that is stored and shown, like `plot` in *Plots*.
- The fact that a “random” number is a calculation that can be repeated is the same idea as the floating point in *Julia as a calculator*: the computer doesn't store what it seems to, but a very well-made approximation.

## What is still missing

Simulation answers “how much?” questions with an approximate number: the proportion of sixes, the number of passes. But many questions are of the kind “for which value?”: at what price do you earn the most? At what point do two curves that aren't straight lines cross? Trying random values until you hit the right one would be slow and never exact. You need to search methodically, and that is the next chapter, *Equations and optimization*.

## Exercises

1. **Twenty coins.** With seed 10, toss 20 coins with `rand(["heads", "tails"], 20)` and count the heads. How many did you expect?

2. **A loaded die.** `rand([1, 2, 3, 4, 5, 6, 6], 7000)` is a die with two sixes on its seven faces. With seed 11, what proportion of sixes do you get? And of ones? What proportions did you expect?

3. **Sevens.** With the thousand rolls from section 4, calculate the proportion of sums that are 7 and compare it with 6/36.

4. **Predict.** What does the last line print?

   ```julia
   using Random
   Random.seed!(5)
   x = rand(1:6)
   Random.seed!(5)
   y = rand(1:6)
   x == y
   ```

5. **The high grades.** With the 300 grades from section 5, how many are above 9? And how many are failing grades? Check that the passes and the fails add up to 300.

6. **π with darts.** Throw 10,000 darts at a square with side 1: `x = rand(10000)` and `y = rand(10000)`, with seed 5. A dart lands inside the quarter circle of radius 1 if `x^2 + y^2 <= 1`. Count the ones inside with `count(x .^ 2 .+ y .^ 2 .<= 1)` and multiply their proportion by 4. What number do you get? Why?

::::{div}
:class: afondo
7. **Ten in one go.** In the cloud or on your computer, with `Random.seed!(1)`, compare `rand(10)` with `[rand() for i in 1:10]` (setting the seed before each one). Are they equal? And `rand(3)` with `[rand() for i in 1:3]`?

8. **Without a seed.** On your computer, open Julia twice and type `rand()` as soon as it starts. Do you get the same number? Do it again with `using Random; Random.seed!(1); rand()`. What does this book do so that it always gives the same numbers?
::::

## Answers

1. `using Random`, `Random.seed!(10)`, `m = rand(["heads", "tails"], 20)` and `count(==("heads"), m)` give 11 heads. The expected number was 10, half of them, but 11 is perfectly normal: with 20 coins, you get between 7 and 13 heads almost nine times out of ten.
2. `t = rand([1, 2, 3, 4, 5, 6, 6], 7000)` and `count(==(6), t) / 7000` give `0.28314285714285714`, close to 2/7 ≈ 0.286: the 6 is in two of the seven boxes. The proportion of ones, `count(==(1), t) / 7000`, gives `0.1467142857142857`, close to 1/7 ≈ 0.143. `rand` picks a box at random, not a value: a repeated value comes up more often.
3. `count(==(7), total) / 1000` gives `0.179`, and `6/36` is `0.16666666666666666`. The difference, a little more than one hundredth, is the normal variation of a thousand rolls; with a million, it would be much closer.
4. It prints `true`: the same seed is set both times, so `x` and `y` are the first roll of the same list. They are both 6.
5. `count(>(9), grades)` gives 8, and `count(<(5), grades)` gives 74 failing grades. With the 226 passes from the section, `226 + 74` is 300. `>=(5)` and `<(5)` don't overlap and don't leave anything out.
6. You get `3.1348`, close to π. The quarter circle has area π/4 and the square has area 1, so the proportion of darts that land inside gets close to π/4 and, multiplied by 4, to π. This is the **Monte Carlo method**: calculating a number with a simulation. To gain one more digit of π you would need about a hundred times as many darts.

::::{div}
:class: afondo
7. They aren't equal: with seed 1, `rand(10)` starts with `0.0491718221481211` and `[rand() for i in 1:10]` with `0.07336635446929285`. For vectors of 8 decimals or more, Julia fills the vector with 8 child generators at the same time. `rand(3)` and `[rand() for i in 1:3]` are equal, because such a short vector is filled number by number.
8. Without a seed, each session starts with a different state, taken from the operating system, and `rand()` gives another number each time. With `Random.seed!(1)`, the first `rand()` is always `0.07336635446929285` in Julia 1.13. This book, and the lab, set that seed at the beginning of each program: that is why their numbers don't change.
::::
