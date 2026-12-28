---
title: Differential equations
subtitle: If you know how something is changing now, you can guess where it will be in a moment
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Equations and optimization* you were looking for a number: the `x` that makes `f(x) = 0`, or the one that makes the volume of a box as large as possible. You found it with loops that get closer pass by pass, with a tolerance to know when to stop.

In *Plots* you learned to draw a list of points with `plot`, and to add another one on top with `plot!`.

## The question

A freshly served cup of coffee is at 90 °C in a room at 20 °C. It cools faster the hotter it is. What temperature will it be in ten minutes? And how does Julia calculate it, if all we know is **how** the temperature **changes**?

## The idea

A **differential equation** says how a quantity changes. The one for the coffee is **Newton's law of cooling**: the temperature goes down at a rate proportional to the difference between it and the temperature of the room,

$$T'(t) = -k\,(T - T_\text{room}).$$

Here the unknown isn't a number but a whole function: the temperature at each instant, `T(t)`.

For a few equations there is a formula. For almost all of them, there isn't. What you can always do is move forward in little steps: if the temperature is now `T` and it is changing at a rate `T'`, after a little while `h` it will be, more or less, `T + h · T'`. From that new point you calculate the rate again, and you take another step. This is **Euler's method**, and it is a loop like the ones in *Deciding and repeating*.

This chapter builds Euler by hand, turns it into a function that works for any equation, draws it, applies it to two equations at once (a spring that oscillates) and discovers that it fails there. It ends with **Runge–Kutta**, the method that fixes the failure. The package professionals use, DifferentialEquations, is in the “In depth” section.

:::{important} You solve a differential equation in steps
Solving a differential equation with a computer means moving forward in steps of size `h`: from the value the function has now and how it is changing, you calculate the value it will have a little later. Each step makes a small error, and the errors add up. With smaller steps the error goes down, but you need more steps. A better method doesn't take smaller steps: it takes smarter ones.
:::

## Building it

### 1 · The coffee, minute by minute

:::{tip} Predict
For a whole minute, Euler uses the cooling rate from the beginning of that minute. Will its coffee be colder or hotter than the real one?
:::

```{code-cell} julia
k = 0.1
Troom = 20.0
T = 90.0
h = 1.0
t = 0.0
while t < 10
    T = T + h * (-k * (T - Troom))
    t += h
end
exact = Troom + (90 - Troom) * exp(-k * 10)
exact - T
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/15-differential-equations-1.json","config":{"columnas":["t","T"],"etiqueta":"Euler's method","fila_en":"fin_iteracion","idea":"Each pass calculates how fast the coffee is cooling now, −k(T − Troom), and assumes that this rate holds for one minute: T + h · T'. Then it moves the clock forward and repeats.","titulo":"The coffee, minute by minute"}}
```

`k = 0.1` says how fast this coffee cools: each minute it loses about 10% of its difference from the room. At the beginning that difference is 70 °C, so it drops about 7 °C; when it gets to 30 °C, it will only drop 1 °C per minute.

Each pass of the loop is one Euler step: the rate right now, `-k * (T - Troom)`, times the time `h`, is added to the temperature. In the table you can see the coffee go from 90 to 83, to 76.7, to 71.03… and reach `44.407490807` at minute 10. Some values have tails such as `61.334300000000006`: it is the rounding of decimals from *Julia as a calculator*.

This equation does have a formula: `T(t) = Troom + 70 · e^(−kt)`, which you can work out with calculus. It gives `45.75156088200096` degrees, so Euler is off by `1.344…` degrees: its coffee is **colder**. Each step uses the rate from the beginning of the minute, when the coffee was hotter and was cooling faster than at the end.

### 2 · A function for any equation

:::{tip} Predict
With 10 steps, Euler is off by about 120 bacteria. With 100 steps, ten times shorter, will the error be divided by 10 or by 100?
:::

```{code-cell} julia
function euler(f, y0, t0, tf, n)
    h = (tf - t0) / n
    t = t0
    y = y0
    for i in 1:n
        y = y + h * f(t, y)
        t = t + h
    end
    return y
end
grows(t, y) = 0.5 * y
euler(grows, 100.0, 0.0, 4.0, 10)
euler(grows, 100.0, 0.0, 4.0, 100)
100 * exp(0.5 * 4)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/15-differential-equations-2.json","config":{"etiqueta":"functions that receive functions","idea":"euler receives the equation as a function f(t, y), which says how y changes at instant t. It goes from t0 to tf in n steps of size h = (tf − t0)/n and returns where it ends up.","titulo":"A function for any equation"}}
```

`euler` receives the equation as a function, `f(t, y)`, just as `bisection` received its own in *Equations and optimization*. It takes `t` even though `grows` doesn't use it, because there are equations in which the rate of change depends on the time of day: the temperature of a room that warms up in the sun, for example.

`grows(t, y) = 0.5 * y` is a population that grows in proportion to its size: a colony of bacteria, for example. It starts with 100 and, after 4 hours, the formula gives `100 · e²`, `738.905609893065`. With 10 steps, Euler gives `619.17364224`, and falls short by about 120 bacteria: each step uses the rate from the beginning, when the colony was smaller.

With 100 steps it gives `724.4646118252336`, an error of 14.4. And if you try 1000, it gives `737.4312390354604`, an error of 1.47. Each time the steps get ten times shorter, the error is divided, more or less, by ten, not by a hundred. Euler is a **first-order** method: its error is proportional to `h`. To gain one digit you have to take ten times as many steps.

### 3 · The solution, in a plot

:::{tip} Predict
Now Euler takes 5-minute steps. Will its line go above or below the exact one?
:::

```{code-cell} julia
using Plots
function euler(f, y0, t0, tf, n)
    h = (tf - t0) / n
    ts = [t0]
    ys = [y0]
    for i in 1:n
        push!(ys, ys[end] + h * f(ts[end], ys[end]))
        push!(ts, ts[end] + h)
    end
    return ts, ys
end
coffee(t, T) = -0.1 * (T - 20)
ts, Ts = euler(coffee, 90.0, 0.0, 30.0, 6)
exact = [20 + 70 * exp(-0.1 * t) for t in 0:30]
plot(0:30, exact, label = "exact", xlabel = "minutes", ylabel = "°C")
plot!(ts, Ts, label = "Euler, 6 steps", marker = :o)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/15-differential-equations-3.json","config":{"etiqueta":"push! · plot!","idea":"This euler stores each instant and each temperature with push!, and returns the two vectors. That way you can draw the whole path, not just where it ends, and compare it with the formula.","titulo":"The coffee, in a plot"}}
```

The solution of a differential equation is a function, and the natural thing is to draw it. For that, this `euler` doesn't return only the end: it stores each instant in `ts` and each temperature in `ys` with `push!`, and returns the two vectors. `ys[end]` is the last value stored, the point from which the next step is taken. And `ts, Ts = euler(…)` unpacks the two vectors into two variables, like the tuples in *Tuples and dictionaries*.

`exact` is the formula, calculated minute by minute with a comprehension. The first line, `plot`, draws the exact curve; `plot!` adds Euler's seven points to it, joined by straight lines.

With 5-minute steps, the first step drops from 90 to 55 in one go, because it assumes that the coffee cools 7 °C per minute for five whole minutes. After 5 minutes, the real coffee is at 62.5 °C. Euler's line always goes **below**, and it reaches 30 minutes with `21.09375` °C instead of 23.49. You can see it in the plot: Euler's first segment is tangent to the curve, and the curve bends upward, away from it.

### 4 · Two equations at once

:::{tip} Predict
A spring without friction always oscillates in the same way. After 63 steps of 0.1 seconds, almost exactly one complete oscillation, will `u` be back at `[1.0, 0.0]`?
:::

```{code-cell} julia
f(u) = [u[2], -u[1]]
u = [1.0, 0.0]
h = 0.1
for i in 1:63
    u = u + h * f(u)
end
u
u[1]^2 + u[2]^2
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/15-differential-equations-4.json","config":{"etiqueta":"a system with vectors","idea":"u stores the position and the velocity of the spring. f(u) says how both change: the position changes with the velocity, and the velocity changes with the opposite of the position. An Euler step with vectors is the same line as with numbers.","titulo":"A spring that gains energy"}}
```

A mass hanging from a spring has two quantities that change at the same time: its position `x` and its velocity `v`. The position changes with the velocity (`x' = v`), and the velocity with the force of the spring, which pushes toward the center (`v' = −x`). They are two equations, a **system**, and you solve them together by keeping the two quantities in a vector, `u = [x, v]`.

`f(u)` returns the vector of the two changes, and the Euler step is written just as it is with numbers: `u + h * f(u)`. The product of a number and a vector and the sum of vectors are the ones from *Vectors and ranges*. On each pass, `u` becomes a new vector.

The exact solution is `x = cos t`, `v = −sin t`: a complete oscillation lasts `2π ≈ 6.28` seconds and goes back to `[1, 0]`. But Euler ends at `[1.3681058326266464, 0.005554814149177023]`: the spring has **stretched** further than when you let it go. And `x² + v²`, which measures the energy of the spring and should always be 1, is `1.8717444252272815`. Euler has given it 87% more energy in a single oscillation. With more passes, the spring would swing further and further, without end.

### 5 · A better method: Runge–Kutta

:::{tip} Predict
Runge–Kutta calculates `f` four times on each step, and Euler once. With steps three times longer than Euler's, 21 steps of 0.3 seconds, will it be further off or closer than Euler in the energy of the spring?
:::

```{code-cell} julia
f(u) = [u[2], -u[1]]
function rk4(f, u, h)
    k1 = f(u)
    k2 = f(u + h / 2 * k1)
    k3 = f(u + h / 2 * k2)
    k4 = f(u + h * k3)
    return u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
end
u = [1.0, 0.0]
for i in 1:21
    u = rk4(f, u, 0.3)
end
u
u[1]^2 + u[2]^2
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/15-differential-equations-5.json","config":{"etiqueta":"fourth-order Runge–Kutta","idea":"Instead of a single slope, rk4 calculates four: at the beginning of the step, two in the middle and one at the end, and it moves forward with an average that gives more weight to the ones in the middle.","titulo":"The spring, with Runge–Kutta"}}
```

Euler's flaw is that it uses the slope from the beginning of the step for the whole step. **Runge–Kutta** (of order 4, the classic one) looks more carefully before it leaps. `k1` is the slope at the beginning, as in Euler. With it, it takes half a step as a trial and calculates the slope there, `k2`. With `k2` it takes half a step from the beginning again and calculates `k3`. With `k3` it takes a whole step as a trial and calculates `k4`. And it moves forward with the average `(k1 + 2k2 + 2k3 + k4) / 6`, which gives twice the weight to the slopes in the middle.

The result: `u` ends at `[0.9997603759745886, -0.016400570346332077]`, and the formula gives `cos(6.3) = 0.99985863638…` and `−sin(6.3) = −0.01681390…`: it is off by less than one thousandth. The energy, `0.9997897880765356`, has moved by 0.02%. Euler, with steps of 0.1, was off by 87%.

And the work is almost the same: 21 steps with four calls to `f` are 84 calls, and Euler made 63. With 63 steps of 0.1, Runge–Kutta gets the energy right to within one millionth (`0.9999991260941256`). To get close to that, Euler would need tens of millions of steps.

::::{div}
:class: afondo
### 6 · Why Euler fails, and what professionals use

**The order of a method.** Euler's error is proportional to `h`: with twice as many steps, half the error. Runge–Kutta's is proportional to `h⁴`: with twice as many steps, **sixteen** times less. With the bacteria from section 2, going from 100 to 200 steps brings Euler's error down from 14.4 to 7.3 bacteria, and Runge–Kutta's from `1.9378544493520167e-6` to `1.2212944966449868e-7`: 15.9 times less. That is why Runge–Kutta is said to be of **order 4**.

**The energy of the spring.** One Euler step takes `[x, v]` to `[x + hv, v − hx]`, and if you do the math, `(x + hv)² + (v − hx)² = (1 + h²)(x² + v²)`. Each step multiplies the energy by `1 + h² = 1.01`, exactly. After 63 steps, `1.01^63 = 1.8717…`, which is what we got in section 4. It isn't bad luck: Euler **always** adds energy to an oscillation. There are methods, called symplectic, that conserve it in the long run; simulations of planets use them.

**Stiff equations.** If the coffee cooled much faster, with `k = 25`, and Euler took steps of 0.1 minutes, each step would multiply the difference from the room by `1 − 2.5 = −1.5`. After 10 steps, the coffee would be at `4056.552734375` degrees, swinging up and down more and more. With steps of 0.01 it gets to 20 °C without any trouble. Euler only works if `h < 2/k`. Equations with very fast and very slow changes at the same time are called **stiff** and call for **implicit** methods, which calculate the step by solving an equation, with bisection or Newton's method, from *Equations and optimization*.

**What professionals use.** The **DifferentialEquations** package (or its part for ordinary equations, **OrdinaryDiffEq**) has hundreds of methods. For the coffee:

```julia
using OrdinaryDiffEq
coffee(T, p, t) = -0.1 * (T - 20)
prob = ODEProblem(coffee, 90.0, (0.0, 30.0))
sol = solve(prob, Tsit5())
sol(10)
```

`Tsit5` is a Runge–Kutta method of order 5 that chooses the size of each step by itself: it makes it larger where the solution changes little and smaller where it changes a lot. Here it took 9 steps, the first of 0.17 minutes and the longest of almost 6.4, and it called `coffee` 57 times. `sol(10)` gives `45.751465078275494`: even though minute 10 isn't one of its steps, `sol` is a function that fills in what lies between them. With the default tolerance it gets three decimals right; with `solve(prob, Tsit5(), reltol = 1e-8, abstol = 1e-8)` it gives `45.75156087255496`, in 38 steps. And if you don't tell it the method, `solve(prob)` chooses one by itself, which switches to an implicit method if it detects that the equation is stiff. Checked with OrdinaryDiffEq 7.8.1; installing it and compiling it for the first time took 12 minutes on the test computer, and `using OrdinaryDiffEq` about 3 seconds.

**And in the lab.** The five programs work in the lab with the same numbers as Julia: they only use additions, products and `exp`, which the lab calculates with Julia's algorithm. DifferentialEquations is a big package; it is in the cloud and on your computer, once you install it with `] add OrdinaryDiffEq`.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia (OrdinaryDiffEq) | Python (SciPy) | R (deSolve) |
|---|---|---|---|
| The equation | `coffee(T, p, t) = -0.1 * (T - 20)` | `def coffee(t, T): return -0.1 * (T - 20)` | `coffee <- function(t, y, p) list(-0.1 * (y - 20))` |
| Solve it | `solve(ODEProblem(coffee, 90.0, (0.0, 30.0)), Tsit5())` | `solve_ivp(coffee, (0, 30), [90.0])` | `ode(c(T = 90), seq(0, 30), coffee, NULL)` |
| Method | the one you ask for; `Tsit5()` is a Runge–Kutta of order 5 | `RK45` by default, a Runge–Kutta of order 5 | `lsoda` by default, which switches to implicit if the equation is stiff |
| The value at `t = 10` | `sol(10)` | with `dense_output = True`, `sol.sol(10)` | the row for `t = 10` |

Watch out for the order of the equation's arguments: Julia puts the value first (`T, p, t`), SciPy the time (`t, T`), and R the time, the value and the parameters (`t, y, p`). And for the default tolerances: at minute 10, SciPy gives `45.76169975400321`, with an error of one hundredth, and R gives `45.751578392635146`, with an error of about two hundred-thousandths. Checked with SciPy 1.18.1 and deSolve 1.40.
:::

## Connections

- Euler is a loop with a running total, like the ones in *Deciding and repeating*: each pass adds a little bit to `T`.
- `euler(f, y0, t0, tf, n)` receives the equation as a function, like `bisection(f, a, b)` in *Equations and optimization*.
- `push!` and `ys[end]` are the ones from *Vectors and ranges*; `ts, Ts = euler(…)` unpacks a tuple, as in *Tuples and dictionaries*.
- `plot` and `plot!` draw the solution and compare it with the formula, as in *Plots*.
- The spring system moves forward with sums of vectors and products by a number, the ones from *Vectors and ranges*.
- Tails such as `61.334300000000006` are the floating point from *Julia as a calculator*.

## What is still missing

Throughout the chapter, `k = 0.1` was given. But where does it come from? Nobody knows it in advance: you have to **measure** it. You take the temperature of the coffee every minute and look for the `k` that makes the equation pass closest to the measurements. And the measurements have errors: the thermometer's reading jumps around a little, the room isn't always at 20 °C. Drawing conclusions from noisy data is the next chapter, *Data and statistics*.

## Exercises

1. **Half-minute steps.** Repeat section 1 with `h = 0.5`. What temperature does the coffee reach after 10 minutes? How much has the error gone down compared with the one-minute steps?

2. **Predict.** With the `euler` from section 2, what does `euler(grows, 100.0, 0.0, 4.0, 1)` give? Do it in your head before you run it.

3. **An iced coffee.** An iced coffee is at 5 °C in the same room. Use the `euler` from section 2 with `coffee(t, T) = -0.1 * (T - 20)` and 100 steps to find out what temperature it will be after 10 minutes. Does it go up or down? And if it starts at exactly 20 °C?

4. **A population with a ceiling.** A colony can't grow without end: it runs out of space. The **logistic** equation `y' = 0.5 · y · (1 − y/1000)` grows almost like the one in section 2 when `y` is small, and stops growing when it reaches 1000. Start with 100 and move forward 20 hours in 200 steps. Where does it get to? And after 5 hours, with 50 steps?

5. **The spring with shorter steps.** Repeat section 4 with `h = 0.01` and 630 steps. Before you run it, use the “In depth” section to predict what `u[1]^2 + u[2]^2` will be.

6. **A stone falling through the air.** As it falls, a stone speeds up because of gravity and slows down because of air resistance: `v' = 9.8 − 0.5 · v`, with `v` in m/s and starting at 0. Use `euler` with 200 steps to calculate its speed after 20 seconds. What number does it get close to? Why? (Hint: when is the acceleration 0?)

::::{div}
:class: afondo
7. **A coffee that explodes.** With `k = 25`, repeat section 1 for about one minute with three different step sizes: `h = 0.1` (10 steps), `h = 0.08` (12 steps) and `h = 0.05` (20 steps). Use a `for` that counts the steps: with `while t < 1`, the first two would take one step too many. Print the first four temperatures for each one. What happens with each `h`? Relate it to the condition `h < 2/k` from the “In depth” section.

8. **A method of order 2.** **Heun's** method is halfway between Euler and Runge–Kutta: it calculates the slope at the beginning, `k1 = f(t, y)`, takes a trial step with it, calculates the slope at the end, `k2 = f(t + h, y + h * k1)`, and moves forward with the average: `y + h / 2 * (k1 + k2)`. Write `heun(f, y0, t0, tf, n)` like the `euler` from section 2 and try it on the bacteria with 100 and 200 steps. What is the error divided by when you double the steps?
::::

## Answers

1. With 20 half-minute steps it reaches `45.094014568597956` degrees. The formula gives 45.7516, so the error is 0.658 degrees, half of what it was with one-minute steps (1.344). That is what Euler's order 1 says: steps half as long, half the error.
2. `300.0`. With a single step, `h = 4`, and Euler does `100 + 4 · grows(0, 100) = 100 + 4 · 50 = 300`. The formula gives 738.9: a single step for four hours is far too long.
3. `euler(coffee, 5.0, 0.0, 10.0, 100)` gives `14.509514880901557`: the iced coffee **warms up**, because `T − 20` is negative and `-0.1 * (T - 20)` is positive. The formula, `20 − 15 · e^(−1)`, gives 14.4818. If it starts at 20 °C, the rate of change is 0 from the beginning and it stays at exactly `20.0`: this is the **equilibrium**.
4. After 20 hours it reaches `999.6446891704732`, almost at the ceiling of 1000 (the logistic formula gives 999.5916). After 5 hours, with 50 steps, it is at `568.9687669393712`; the formula gives 575.12. At the beginning it grows almost like `100 · e^(0.5t)`, but it slows down as it gets close to 1000.
5. Each step multiplies the energy by `1 + h² = 1.0001`, so after 630 steps it should be `1.0001^630 ≈ 1.0650`. Julia gives `1.0650234846256847` (and `1.0001^630` gives `1.0650234846256765`: the difference is in the last digits, because of the rounding at each step). With steps ten times shorter, Euler still gives energy away, 6.5%.
6. After 20 seconds it is going at `19.599312967741525` m/s. It gets close to 19.6, the **terminal velocity**: when `v = 9.8 / 0.5 = 19.6`, the acceleration `9.8 − 0.5 · v` is 0, the air slows it down as much as gravity speeds it up, and the speed stops changing. Like the coffee at 20 °C in exercise 3, it is an equilibrium.

::::{div}
:class: afondo
7. With `h = 0.1`, each step multiplies the difference from 20 °C by `1 − 2.5 = −1.5`: the coffee goes to `-85.0`, `177.5`, `-216.25`, `374.375`… and ends at `4056.552734375`. With `h = 0.08 = 2/k`, the factor is exactly −1: it jumps between `-50.0` and `90.0` forever. With `h = 0.05`, the factor is −0.25: the first step goes down to `2.5` (colder than the room, which makes no physical sense), but after that it swings less and less, `24.375`, `18.90625`, `20.2734375`, and it ends at `20.000000000063665`. Euler is stable only if `|1 − hk| < 1`, that is, if `h < 2/k`; and for it not to swing, `h < 1/k`.
8. With 100 steps, Heun gives `738.8085615092286`, with an error of `0.0970483838364089`; with 200, `738.8811640979804`, with `0.02444579508460265`. The error is divided by 3.97, almost 4 = 2²: Heun is of **order 2**. Euler divided it by 2 and Runge–Kutta by 16.
::::
