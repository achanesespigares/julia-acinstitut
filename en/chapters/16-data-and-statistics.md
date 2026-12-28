---
title: Data and statistics
subtitle: Measurements come with noise; statistics gets out of them what they say and how far you can trust it
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Differential equations* you calculated how a cup of coffee cools with Newton's law, `T' = −k (T − 20)`, and `k = 0.1` was given. In *Probability and simulation* you learned to draw random numbers with `rand` and `randn`, and you saw that with many repetitions randomness becomes predictable.

## The question

If you measure the temperature of a coffee every two minutes, how do you get the `k` of your coffee out of those measurements? The measurements don't fall exactly on any curve: the thermometer's reading jumps around a little. What number do you give, and how far can you trust it?

## The idea

You **summarize** some data with a few numbers: where its center is (the **mean**, the **median**) and how far the data strays from it (the **standard deviation**). Those summaries live in the **Statistics** package, which comes with Julia.

Real measurements have **noise**: small errors that sometimes go up and sometimes down. To get a number out of them, such as the coffee's `k`, you look for the model that passes **closest** to them all at once. This is the method of **least squares**, and for a line you write it with two means and two sums.

And since other measurements would have given a slightly different `k`, the result isn't a number by itself, but a number with its **uncertainty**. The chapter calculates it with an idea from *Probability and simulation*: repeating the experiment many times, but with the data you already have. This is called **resampling**.

:::{important} A result without its uncertainty is only half a result
Any number calculated from measurements inherits their noise. That is why you give a statistical result with its margin: “`k` is 0.098, and it is almost certainly between 0.094 and 0.104”. The number only says what you measured; the margin says how far you can trust it.
:::

## Building it

### 1 · Summarizing some data

:::{tip} Predict
While copying one more grade, someone writes 85 instead of 8.5. Which will change more: the mean or the median?
:::

```{code-cell} julia
using Statistics
grades = [6.5, 7.0, 5.5, 8.0, 9.5, 4.0, 7.5, 6.0, 7.0, 8.5, 3.0, 7.5]
average = mean(grades)
middle = median(grades)
deviation = std(grades)
sort(grades)
wrong = [grades; 85.0]
mean(wrong)
median(wrong)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/16-data-and-statistics-1.json","config":{"etiqueta":"mean · median · std","idea":"The mean adds up and divides; the median sorts and keeps the one in the middle; the standard deviation measures how far the data strays from the mean. One wrong piece of data moves the mean a lot and the median hardly at all.","titulo":"Twelve grades in three numbers"}}
```

`using Statistics` loads the statistics functions. **`mean`** is the usual average: it adds up the twelve grades and divides by twelve, `6.666666666666667`. **`median`** sorts the grades and keeps the one in the middle; with twelve there are two in the middle, the two 7s, and it gives the point halfway between them, `7.0`. `sort(grades)` shows that order.

**`std`** is the standard deviation, `1.8381479480139455`: how far a “typical” grade is from the mean. It is calculated as the square root of the average of the squared distances, dividing by `n − 1` instead of `n`. With these grades, it says that most of them are between 6.67 − 1.84 and 6.67 + 1.84, more or less between 4.8 and 8.5.

Then `[grades; 85.0]` adds a badly copied grade at the end, like `vcat` with matrices. The mean jumps to `12.692307692307692`, a grade that nobody has. The median is still `7.0`: the 85 goes last when you sort, and the middle hardly moves. That is why, if the data may have errors or extreme values, the median is more **robust**.

### 2 · Measuring with noise

:::{tip} Predict
A thermometer is off by about half a degree each time. If you take 10 measurements and give their average, will you be further off, closer or the same as with a single one?
:::

```{code-cell} julia
using Statistics, Random
Random.seed!(7)
readings = 45.75 .+ 0.5 .* randn(10)
mean(readings)
std(readings)
std(readings) / sqrt(10)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/16-data-and-statistics-2.json","config":{"etiqueta":"the error of the mean","idea":"Each measurement is the true value plus a random error. The errors partly cancel each other out, and the mean gets closer to the true value than a single measurement: its standard error is the standard deviation divided by the square root of n.","titulo":"Ten measurements of the same coffee"}}
```

This program simulates a thermometer: the coffee is really at 45.75 °C, and each measurement adds a random error to it. `randn(10)` gives ten numbers from the bell curve in *Probability and simulation*, and multiplying them by 0.5 makes the typical error half a degree.

The ten measurements go from 45.12 to 46.93: one is off by more than a degree. But their mean, `45.79553831111572`, is only off by 0.05. The errors of some measurements partly cancel out those of others.

`std(readings)`, `0.5727355037925593`, estimates the error of **one** measurement: close to the 0.5 we put in. And divided by `√10` it gives `0.18111486888284922`, the **standard error of the mean**: the mean of `n` measurements is off by about `√n` times less than a single one. With 10 measurements, about three times less; to be off by ten times less, you would need a hundred.

### 3 · The coffee measurements

:::{tip} Predict
If the temperature goes down like `20 + 70 · e^(−kt)`, what shape will the plot of `log(T − 20)` have?
:::

```{code-cell} julia
using Plots
t = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
T = [89.7, 76.7, 67.4, 57.8, 51.6, 45.2, 40.0, 36.3, 33.6, 32.7, 29.9]
scatter(t, T, label = "measurements", xlabel = "minutes", ylabel = "°C")
y = log.(T .- 20)
scatter(t, y, label = "log(T − 20)", xlabel = "minutes")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/16-data-and-statistics-3.json","config":{"etiqueta":"scatter · log.","idea":"The measurements go down like a curve. If you take the logarithm of T − 20, the exponential curve becomes a line, and a line is much easier to fit.","titulo":"Eleven measurements of the coffee"}}
```

These eleven measurements, one every two minutes, are what a kitchen thermometer that shows tenths of a degree would give. So that we know which answer is the right one, they have been made up: they are the coffee curve with `k = 0.1` plus a random error of about eight tenths of a degree, rounded to tenths. The first plot, with `scatter` (separate points, as in *Plots*), shows the curve that went down in *Differential equations*, but with the points a little scattered: that is the noise.

The trick is in the second part. If `T = 20 + A · e^(−kt)`, then `T − 20 = A · e^(−kt)`, and taking logarithms,

$$\log(T - 20) = \log A - k\,t.$$

This is a **line**, with slope `−k`. `log.(T .- 20)` calculates that logarithm for each measurement, with the dot from *Indexing, filters and the dot*, and the second plot confirms it: the points fall almost in a straight line, from `4.2442…` to `2.2925…`. Now the problem is to find the line that fits them best.

### 4 · The line that passes closest

:::{tip} Predict
The measurements were made up with `k = 0.1`. Will you get exactly 0.1?
:::

```{code-cell} julia
using Statistics, Plots
t = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
T = [89.7, 76.7, 67.4, 57.8, 51.6, 45.2, 40.0, 36.3, 33.6, 32.7, 29.9]
y = log.(T .- 20)
function fit_line(x, y)
    mx = mean(x)
    my = mean(y)
    b = sum((x .- mx) .* (y .- my)) / sum((x .- mx) .^ 2)
    a = my - b * mx
    return a, b
end
a, b = fit_line(t, y)
k = -b
A = exp(a)
curve = [20 + A * exp(-k * s) for s in 0:20]
scatter(t, T, label = "measurements", xlabel = "minutes", ylabel = "°C")
plot!(0:20, curve, label = "fit")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/16-data-and-statistics-4.json","config":{"etiqueta":"least squares","idea":"The least-squares line is the one that makes the sum of the squares of the vertical distances to the points as small as possible. Its slope comes from two sums: how x and y vary together, divided by how x varies by itself.","titulo":"The k of your coffee"}}
```

Of all the possible lines, the **least-squares** one is the one that makes the sum of the squares of the vertical distances from the points to the line as small as possible. With calculus you can prove that its slope is

$$b = \frac{\sum (x_i - \bar x)(y_i - \bar y)}{\sum (x_i - \bar x)^2},$$

where `x̄` and `ȳ` are the means, and that it goes through the point `(x̄, ȳ)`. `fit_line` writes it just like that: `x .- mx` subtracts the mean from each element, `.*` multiplies element by element and `sum` adds up. And it returns both things, `a` and `b`, as a tuple.

You get `b = -0.098310849167036`, so `k = 0.098310849167036`, and `A = exp(a) = 68.51889…`. It isn't exactly 0.1: with another eleven measurements you would have got another number. But it is very close, and the fitted curve, drawn with `plot!` on top of the measurements, runs right through the middle of them.

A curiosity: the fit says that the coffee started at `20 + 68.52 = 88.52` degrees, and the first measurement said 89.7. A single measurement has its own error; the fit uses all eleven at once.

### 5 · How far can you trust it?

:::{tip} Predict
Resampling repeats the fit 100 times with measurements picked at random from the eleven there are. Will the true 0.1 be inside the margin you get?
:::

```{code-cell} julia
using Statistics, Random, Plots
t = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
T = [89.7, 76.7, 67.4, 57.8, 51.6, 45.2, 40.0, 36.3, 33.6, 32.7, 29.9]
y = log.(T .- 20)
function fit_line(x, y)
    mx = mean(x)
    my = mean(y)
    b = sum((x .- mx) .* (y .- my)) / sum((x .- mx) .^ 2)
    return my - b * mx, b
end
Random.seed!(1)
ks = Float64[]
for pass in 1:100
    i = rand(1:11, 11)
    a, b = fit_line(t[i], y[i])
    push!(ks, -b)
end
sorted = sort(ks)
sorted[3], sorted[98]
histogram(ks, label = "resampled k")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/16-data-and-statistics-5.json","config":{"etiqueta":"resampling (bootstrap)","idea":"Each pass picks 11 measurements at random from the 11 there are, with repeats allowed, and fits the line again. The 100 values of k you get say how much the result could have changed with other measurements.","titulo":"The margin of k"}}
```

Ideally, you would repeat the coffee experiment many times and see how much `k` changes. You can't, but you can imitate it: on each pass, `rand(1:11, 11)` picks eleven positions at random, **with repeats allowed**, and `t[i]` and `y[i]` are eleven measurements taken from the ones there are. Some come up twice and others not at all, as if it were another, similar experiment. You fit the line and store the `k` with `push!`.

This is **resampling**, also known as the *bootstrap* (from pulling yourself up by your own bootstraps). The 100 values of `k` go from 0.0899 to 0.1049. Once they are sorted, the third and the ninety-eighth leave out about 2.5% on each side: the **95% interval** goes from `0.09392872971629712` to `0.10428083514666348`.

So the answer to the chapter's question is: **`k` is 0.098, and it is almost certainly between 0.094 and 0.104**. The true 0.1 is inside. The histogram, with the `histogram` from *Probability and simulation*, shows how the 100 values are spread out: 61 of them fall between 0.096 and 0.100, and only 10 are more than 0.005 away from the 0.098 of the fit.

::::{div}
:class: afondo
### 6 · What lies behind it

**Why `n − 1`.** `std` divides by `n − 1` and not by `n` because the distances are measured to the mean of the data itself, which is closer to the data than the true value is. Dividing by `n` would give deviations that are a little too small, especially with little data. With `std(grades, corrected = false)` you divide by `n`. NumPy, on the other hand, divides by `n` by default: `np.std(T)` gives 18.895 and `np.std(T, ddof = 1)` gives 19.817, like `std(T)` in Julia.

**Correlation.** `cor(t, y)` measures whether two things go up or down together, from −1 to 1. With the coffee measurements it gives `-0.9979293276851381`: almost −1, an almost perfect line going down. But a high correlation doesn't say that one thing causes the other, nor that the relationship is really a line: only that these points fall close to one.

**Least squares with a matrix.** You also get the line with the backslash from *Linear algebra*: with `X = [ones(11) t]`, `X \ y` solves a system of 11 equations and 2 unknowns that has no exact solution, and Julia gives the least-squares one (with the QR factorization). It gives `[4.227109482547706, -0.09831084916703602]`, the same as `fit_line` except for the last digits. It is the way to fit models with many parameters. The lab can't solve systems that aren't square yet.

**The logarithm changes the weight of each measurement.** At the end, the coffee is close to 20 °C and `T − 20` is small: an error of 0.5 degrees in `T − 20 = 10` is 5%, and the logarithm makes it bigger. The line gives those measurements more weight than they deserve. The **LsqFit** package fits the curve `20 + A · e^(−kt)` directly, without logarithms, looking for the parameters with a method similar to Newton's, from *Equations and optimization*: it gives `k = 0.10063758699162902`, closer to the true 0.1, with a 95% interval from 0.0975 to 0.1037. Checked with LsqFit 0.16.1.

**The statistics packages.** `Statistics` has the basics (`mean`, `median`, `std`, `var`, `cor`, `quantile`). **StatsBase** adds weights, modes and sampling; **GLM** fits regressions and gives a table with their errors and intervals, like R: `lm(@formula(y ~ t), data)`. With this data, its 95% interval for the slope goes from −0.1031 to −0.0935, that is, `k` between 0.0935 and 0.1031: very similar to the one from resampling. Checked with GLM 1.9.5.

**And in the lab.** The five programs work in the lab with the same numbers as Julia. There is one detail: with 16 or more decimal numbers, Julia's `sum`, `mean` and `std` add in an order that depends on the processor (to go faster), and the last digit may change from one computer to another. The lab only calculates them with fewer than 16 decimal numbers, or when the sum is exact; if not, it tells you so and sends you to the cloud. That is why the data in this chapter has fewer than 16 values.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python (NumPy, SciPy) | R |
|---|---|---|---|
| Mean and median | `mean(T)`, `median(T)` | `np.mean(T)`, `np.median(T)` | `mean(T)`, `median(T)` |
| Standard deviation | `std(T)` (by `n − 1`) | `np.std(T, ddof = 1)` (by default, by `n`) | `sd(T)` (by `n − 1`) |
| Correlation | `cor(t, y)` | `np.corrcoef(t, y)[0, 1]` | `cor(t, y)` |
| Least-squares line | `[ones(11) t] \ y`, or `lm` from GLM | `scipy.stats.linregress(t, y)` | `lm(y ~ t)` |
| Fit a curve | `curve_fit` from LsqFit | `scipy.optimize.curve_fit` | `nls(T ~ 20 + A * exp(-k * t), …)` |

R is a language made for statistics, and it shows: `lm(y ~ t)` gives the line, and `confint` its 95% interval for the slope, from −0.1031 to −0.0935. SciPy gives the same slope with `linregress` (`-0.09831084916703599`) and the same `k` as R with `curve_fit` (0.10064). Checked with R 4.3.3 and SciPy 1.18.1.
:::

## Connections

- `mean`, `median` and `std` summarize a vector, like `sum` and `maximum` in *Vectors and ranges* and `count` in *Indexing, filters and the dot*.
- `log.(T .- 20)` and `(x .- mx) .* (y .- my)` are the dot from *Indexing, filters and the dot*.
- `[grades; 85.0]` joins vectors with the semicolon, the one that separated the rows in *Matrices*.
- The noisy measurements are simulated with the `randn` and the seed from *Probability and simulation*; resampling is a simulation with the data you already have.
- The curve you fit is the solution for the coffee from *Differential equations*, and the least-squares fit is the `A \ b` from *Linear algebra* when there are more equations than unknowns.
- `scatter`, `plot!` and `histogram` are the ones from *Plots* and *Probability and simulation*.

## What is still missing

This chapter brings the part on scientific computing to an end. You can now solve systems, draw, simulate, look for roots, solve differential equations step by step and fit data. But all this time you have been using functions such as `mean`, `sort` or `+` without asking yourself what Julia does with them internally: why does the same `+` work for integers, decimals, fractions and vectors? What exactly is a `Float64` or a `Vector{Float64}`, and why does it matter? That is the next part, *Julia on the inside*, which starts with *The type system*.

## Exercises

1. **Another class.** The grades of another class are `[5.0, 5.5, 6.0, 6.5, 7.0, 7.0, 7.5, 8.0, 8.5, 9.0]`. Calculate their mean, their median and their standard deviation, and compare them with the ones from section 1. Which class is more even?

2. **Predict.** What do `median([1, 2, 3, 100])` and `mean([1, 2, 3, 100])` give? Do it in your head before you run it.

3. **More measurements.** Repeat section 2 with 4 measurements and with 15, without changing the seed. How does the standard error of the mean, `std(readings) / sqrt(n)`, change? How far off is the mean in each case?

4. **Hours of study.** Six students studied 1, 2, 3, 4, 5 and 6 hours, and got `[4.5, 5.0, 6.5, 6.0, 7.5, 8.5]`. Use the function `fit_line` from section 4 to fit a line. How much does the grade go up, on average, for each hour? What grade does it predict for 7 hours? Would you trust what it predicts for 20?

5. **The residuals.** After section 4, calculate `r = y .- (a .+ b .* t)`, how far each point is from the line. What is `sum(r)`? Which measurement is furthest from the line?

6. **Without the last measurement.** Repeat the fit from section 4 with the first ten measurements, `t[1:10]` and `y[1:10]`. What `k` do you get? Why do you think it changes so much when you remove a single measurement?

::::{div}
:class: afondo
7. **Fitting without logarithms.** Fit the curve `20 + A · e^(−kt)` to the temperatures directly. For each `k` in `0.090:0.0005:0.110`, the best `A` is `sum(e .* (T .- 20)) / sum(e .^ 2)`, with `e = exp.(-k .* t)`; calculate the sum of the squares of the errors, `sum((T .- 20 .- A .* e) .^ 2)`, and use `findmin` to find the `k` that makes it smallest. Compare it with the one from section 4 and with the one from LsqFit in the “In depth” section.

8. **The margin of a mean.** Do the resampling from section 5 with the mean of the ten measurements from section 2: 100 passes, each with `mean(readings[i])` and `i = rand(1:10, 10)`. Compare the 95% interval with “the mean plus or minus two standard errors”.
::::

## Answers

1. Mean `7.0`, median `7.0` and standard deviation `1.2909944487358056`. The standard deviation is smaller than the one in section 1 (1.84): this class is more even, with the grades closer together around the mean. Also, the mean and the median are the same, because the grades are spread out equally on both sides.
2. `median([1, 2, 3, 100])` gives `2.5`, the point halfway between 2 and 3. `mean` gives `26.5`: the 100 drags the mean up, even though three of the four values are no larger than 3. It is the same thing that happened with the 85 in section 1.
3. With 4 measurements, the mean is `45.87958598502873` (it is off by 0.13) and the standard error is `0.404150228377741`. With 15, the mean is `45.75234019534167` (it is off by 0.002) and the standard error is `0.12780381031079294`. The standard error goes down from 0.40 to 0.13, about three times: `√(15/4) ≈ 1.9` times because there are more measurements, and the rest because the `std` of 4 measurements (0.81) was high, while that of 15 (0.49) is close to the true 0.5. With few measurements, even the error is badly estimated.
4. With the hours in `h` and the grades in `g`, `fit_line(h, g)` gives `a = 3.633333333333333` and `b = 0.7714285714285715`: each hour raises the grade by about 0.77. For 7 hours it predicts `9.033333333333333`. For 20, the line would give more than 19, an impossible grade: the line is only valid close to the data it was made from. Predicting far away from the data is called **extrapolating**, and it is dangerous.
5. `sum(r)` gives `7.105427357601002e-15`, practically 0: in the least-squares line the residuals always add up to 0 (apart from the rounding), because it goes through the point of the means. The furthest measurement is the tenth, the one for minute 18 (32.7 °C), with a residual of `0.0840877959234887`: the thermometer read too high.
6. With ten measurements you get `k = 0.09936559109815457`, closer to 0.1 than with all eleven. The last measurement, 29.9 °C, is very close to 20 °C, and its logarithm makes the thermometer's error bigger, as the “In depth” section explains. That is why it weighs so much on the line.

::::{div}
:class: afondo
7. The minimum is at `k = 0.1005`, with a sum of squares of `4.496356809125647`. It is much closer to 0.1 than the 0.0983 of the line, and it almost matches the `0.10063…` from LsqFit (the grid goes in steps of 0.0005). Fitting the temperatures directly doesn't make the noise of the last measurements bigger.
8. With `Random.seed!(1)` before the loop, as in section 5, the resampling interval goes from `45.548709262304655` to `46.127881091159146`; the mean plus or minus two standard errors goes from `45.43330857335002` to `46.15776804888142`. Both contain the true 45.75 and they are similar, although the one from resampling is somewhat narrower: with only ten measurements, a hundred resamples give an approximate margin.
::::
