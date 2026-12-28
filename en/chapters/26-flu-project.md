---
title: "Project 1 · The boarding school flu"
subtitle: A real model, from fourteen numbers to the notebook
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In January 1978, after the holidays, a boy came back to a boarding school in the north of England with the flu. 763 boys lived at the school. Two weeks later, 512 of them had been through the infirmary. Every day somebody counted how many were in bed, and the *British Medical Journal* published the count in a short note, on March 4, 1978, with a figure. Those fourteen numbers have become the classic example in epidemiology courses.

In this project we explain them with a model, and to do that we put together almost the whole book: reading a string and turning it into numbers, functions, differential equations, optimization, plots, tests, a reproducible environment, a Pluto notebook and, in the “In depth” section, several cores.

## The question

Can a model with only two numbers explain how the outbreak grew and died out? And if it can, what do those two numbers say about the flu: how contagious it was, and how long it took a boy to get better?

## The plan

A Julia project lives in a **folder**, with its environment (chapter 23) and a place for each thing:

```text
flu/
├─ Project.toml            the packages it uses: Plots and Test
├─ Manifest.toml           their exact versions
├─ data/
│  └─ boarding_school.csv  the fourteen days, just as they were transcribed
├─ src/
│  └─ Epidemic.jl          the module: read_data, sir, take_step, simulate, error2, fit
├─ test/
│  └─ runtests.jl          the tests
├─ analysis.jl             everything in one go
└─ notebook.jl             a Pluto notebook with sliders
```

And it moves forward in five steps: **looking** at the data (chapters 2 and 6), writing **the model** (chapters 5 and 15), **simulating** the outbreak and plotting it (chapters 12 and 15), **fitting** the two numbers to the data (chapter 14) and **checking it and presenting it** with tests and a notebook (chapters 22 to 24).

:::{important} Two numbers for fourteen data points
The model has two numbers we don't know, β and γ, and there are fourteen data points. If two numbers are enough to follow fourteen, the model has captured something true about the flu. And where it doesn't follow them, it will be telling us something too: what it is missing.
:::

You can download the whole folder: [flu.zip](https://julia.antonychanes.com/en/datos/proyectos/flu.zip). To repeat the project, open a terminal in it, install its packages the first time with `julia --project=. -e 'using Pkg; Pkg.instantiate()'`, and type `julia --project=. analysis.jl`.

## Building it

### 1 · Looking at the data

A CSV file is plain text: one line per day, with the columns separated by commas. Here we write it inside the program, with `\n` where each line ends, so that the viewer can read it. In the project, `read_data` does the same with the lines of the file, which `readlines` gives.

:::{tip} Predict
The text has a header line and fourteen days. How many boxes will `in_bed` end up with? And what type are the pieces `split` gives: numbers or strings?
:::

```{code-cell} julia
text = "day,in_bed\n1,3\n2,8\n3,26\n4,76\n5,225\n6,298\n7,258\n8,233\n9,189\n10,128\n11,68\n12,29\n13,14\n14,4"
lines = split(text, "\n")
in_bed = Int[]
for l in lines[2:end]
    parts = split(l, ",")
    push!(in_bed, parse(Int, parts[2]))
end
in_bed
other = [3, 8, 28, 76, 222, 293, 257, 237, 192, 126, 70, 28, 12, 5]
differ = findall(in_bed .!= other)
maximum(abs.(in_bed .- other))
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/26-flu-project-1.json","config":{"etiqueta":"data","idea":"split cuts the text into lines and each line into two pieces, which are still strings. parse converts the second one into an integer, and push! stores it. At the end, the other transcription of the same data doesn't match on 11 of the 14 days.","titulo":"From a string to fourteen numbers"}}
```

`split` gives pieces of text (`SubString{String}`, chapter 6), not numbers: `"298"` isn't `298`. That is why you need `parse(Int, …)`. We skip the first line, the header, with `lines[2:end]`.

The last two lines hold a surprise. The 1978 note only published a figure, so every book that uses the data had to read it off that figure, and they didn't all read the same numbers. `in_bed` is the transcription in the R package outbreaks, which takes it from a 2006 book on mathematical biology (De Vries and others). `other` is the one in the R package epimdr. The two agree on the first, second and fourth days, and on the other eleven they differ by up to 5 boys. There is no “right” version: they are two readings of the same figure. In section 4 we will see whether that changes the answer.

The project's file has four columns: the day, the date (from January 22 to February 4, 1978), the boys in bed and the convalescent ones. We use the ones in bed.

### 2 · The SIR model

The simplest model of an epidemic sorts the boys into three groups: **S**, *susceptible*, healthy boys who can catch the flu; **I**, *infected*, who are sick and pass it on; and **R**, *recovered*, who no longer catch it or pass it on. Two things happen every day:

- **infections** = β · S · I / N: the more sick boys and the more healthy boys there are, the more encounters between them, and a part of those encounters passes on the flu. N = 763 is the total number of boys, and β measures how contagious the flu is.
- **recoveries** = γ · I: the sick boys get better at a rate that is a fixed fraction of how many there are. If γ = 0.5, that rate is half of them per day; a sick boy spends, on average, 1/γ days in bed.

Infections go from S to I, and recoveries go from I to R. It is a system of three differential equations, like the spring in chapter 15, and `sir` calculates, for some values of S, I and R, how much each one changes in a day.

:::{tip} Predict
With β = 1.67 and γ = 0.44, at first there are 762 healthy boys and 1 sick one. Later on there are, for example, 400 healthy, 250 sick and 113 recovered. At which of the two moments does the number of sick boys grow faster? About ten times faster, or about a hundred?
:::

```{code-cell} julia
N = 763
function sir(u, β, γ)
    infections = β * u[1] * u[2] / N
    recoveries = γ * u[2]
    return [-infections, infections - recoveries, recoveries]
end
at_first = sir([762.0, 1.0, 0.0], 1.67, 0.44)
midway = sir([400.0, 250.0, 113.0], 1.67, 0.44)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/26-flu-project-2.json","config":{"etiqueta":"SIR model","idea":"sir receives the vector u = [S, I, R] and returns how much each group changes in a day. What the healthy boys lose, the sick ones gain, and what the sick ones lose, the recovered ones gain.","titulo":"Three groups and two arrows"}}
```

At first there are 1.67 infections a day and 0.44 recoveries: the number of sick boys grows by 1.23 a day. In the middle of the outbreak there are 218.9 infections and 110 recoveries: it grows by 108.9 a day, almost ninety times faster. Nothing has changed about the flu; what changes is that there are many more sick boys to pass it on.

Look at the sum of each vector: −1.67 + 1.23 + 0.44 = 0. Nobody appears or disappears; they only change groups. It is the first thing we will check in section 5.

### 3 · Simulating the outbreak

`sir` says how things change at one instant. To find out how they develop day by day, we move forward with Runge–Kutta, the fourth-order method from chapter 15: `take_step` is its `rk4`, with β and γ passed on to `sir`. We take one step per day, with `h = 1.0`, and store the number of sick boys each day. We start with a single sick boy.

:::{tip} Predict
With β = 1.67 and γ = 0.44, on which day will the most boys be in bed? In the data it was the sixth, with 298.
:::

```{code-cell} julia
using Plots
in_bed = [3, 8, 26, 76, 225, 298, 258, 233, 189, 128, 68, 29, 14, 4]
N = 763
function sir(u, β, γ)
    infections = β * u[1] * u[2] / N
    recoveries = γ * u[2]
    return [-infections, infections - recoveries, recoveries]
end
function take_step(u, h, β, γ)
    k1 = sir(u, β, γ)
    k2 = sir(u + h / 2 * k1, β, γ)
    k3 = sir(u + h / 2 * k2, β, γ)
    k4 = sir(u + h * k3, β, γ)
    return u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
end
function simulate(β, γ, days)
    u = [N - 1.0, 1.0, 0.0]
    sick = Float64[]
    for d in 1:days
        u = take_step(u, 1.0, β, γ)
        push!(sick, u[2])
    end
    return sick
end
I = simulate(1.67, 0.44, 14)
scatter(1:14, in_bed, label = "in bed (data)")
plot!(1:14, I, label = "SIR model")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/26-flu-project-3.json","config":{"etiqueta":"simulation","idea":"Each day, take_step calls sir four times and moves forward with the Runge–Kutta average. simulate stores the number of sick boys each day. The plot puts the data and the model side by side. It is a long trace: “Skip the call” goes straight to what each call returns.","titulo":"Fourteen days of flu"}}
```

This trace is long: 14 days with four calls to `sir` each. When you reach a call you already understand, the **Skip the call** button (or the S key) goes straight to the step where it returns its result.

The model puts the peak on the sixth day, with 288 sick boys, and so does the data, with 298. Until day 9, the two curves stay close. At the end they move apart: on day 14, the model still has 25.6 boys in bed, and the data has 4. In the model, the boys get better more slowly than they really did. We will come back to this in the connections.

### 4 · Fitting β and γ

β = 1.67 and γ = 0.44 didn't come out of nowhere: they are the best ones. But best in what sense? As in chapter 16, we measure how wrong the model is with the **sum of the squared errors**: for each day, the difference between the model and the data, squared, and all of them added up. The smaller, the better. And we look for the β and the γ that make it smallest, as in chapter 14: by trying values.

:::{tip} Predict
With γ = 0.44, we try three values of β: 1.3, 1.67 and 2.0. Which one will give the smallest error? And will the error of the other two be twice as large, ten times as large, or even more?
:::

```{code-cell} julia
in_bed = [3, 8, 26, 76, 225, 298, 258, 233, 189, 128, 68, 29, 14, 4]
N = 763
function sir(u, β, γ)
    infections = β * u[1] * u[2] / N
    recoveries = γ * u[2]
    return [-infections, infections - recoveries, recoveries]
end
function take_step(u, h, β, γ)
    k1 = sir(u, β, γ)
    k2 = sir(u + h / 2 * k1, β, γ)
    k3 = sir(u + h / 2 * k2, β, γ)
    k4 = sir(u + h * k3, β, γ)
    return u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
end
function simulate(β, γ, days)
    u = [N - 1.0, 1.0, 0.0]
    sick = Float64[]
    for d in 1:days
        u = take_step(u, 1.0, β, γ)
        push!(sick, u[2])
    end
    return sick
end
error2(β, γ) = sum((simulate(β, γ, 14) .- in_bed) .^ 2)
βs = [1.3, 1.67, 2.0]
errors = [error2(β, 0.44) for β in βs]
findmin(errors)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/26-flu-project-4.json","config":{"etiqueta":"fitting","idea":"error2 simulates the outbreak with a β and a γ and adds up the squared errors of the fourteen days. The comprehension does it with three values of β, and findmin says which one is smallest and what position it is in. Each error2 is a whole simulation: skip it with “Skip the call”.","titulo":"How wrong is it?"}}
```

With β = 1.67, the error is 4,113.5. With 1.3, the outbreak grows too slowly and the error goes up to 102,433; with 2.0, too fast, and it reaches 55,297. With 20% more contagion, the error is 13 times as large; with 22% less, 25 times. The outbreak is very sensitive to β.

Trying three values of β with a fixed γ is one line on a plane. The real search is a grid, like the one for the box in chapter 14 but in two dimensions: every β from 1.0 to 2.5 in steps of a hundredth, and every γ from 0.2 to 0.8, in steps of a hundredth too. That is 151 × 61 = 9,211 simulations. It is the function `fit` in the module:

```julia
function fit(data, βs, γs)
    best = (Inf, 0.0, 0.0)
    for β in βs, γ in γs
        e = error2(β, γ, data)
        if e < best[1]
            best = (e, β, γ)
        end
    end
    return best
end
```

```julia
julia> fit(in_bed, 1.0:0.01:2.5, 0.2:0.01:0.8)
(4113.470600941394, 1.67, 0.44)
```

Julia does the 9,211 simulations in about four hundredths of a second. β = 1.67, γ = 0.44 wins, the same β as on the line above. And with the other transcription of the data, `other`, the same pair wins, with an error of 4,221.1. The two readings of the figure are different, but what they say about the flu is the same: the answer doesn't depend on those differences.

### 5 · Checking it and presenting it

Before you believe a model, you check that it does what it says, with tests (chapter 22). The easiest thing to check is what we already know has to happen, without looking at the data. Nobody appears or disappears, so, after a step, S + I + R still has to be 763. And without infections, with β = 0, the outbreak has to die out.

:::{tip} Predict
Will both tests pass? The first one compares with `≈` and not with `==`: why?
:::

```{code-cell} julia
using Test
N = 763
function sir(u, β, γ)
    infections = β * u[1] * u[2] / N
    recoveries = γ * u[2]
    return [-infections, infections - recoveries, recoveries]
end
function take_step(u, h, β, γ)
    k1 = sir(u, β, γ)
    k2 = sir(u + h / 2 * k1, β, γ)
    k3 = sir(u + h / 2 * k2, β, γ)
    k4 = sir(u + h * k3, β, γ)
    return u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
end
u = take_step([762.0, 1.0, 0.0], 1.0, 1.67, 0.44)
@test sum(u) ≈ 763
@test sir([762.0, 1.0, 0.0], 0.0, 0.44)[2] < 0
R0 = 1.67 / 0.44
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/26-flu-project-5.json","config":{"etiqueta":"tests","idea":"A step of the model doesn't create or destroy boys: S + I + R is still 763. And without infections, the number of sick boys can only go down. Both tests pass. R0, the number of boys each sick boy infects at first, is almost 3.8.","titulo":"What has to happen"}}
```

Both pass. The first one uses `≈` because calculations with decimals can leave a difference in the last digit (chapter 1). Here it gives exactly `763.0`, but a test shouldn't depend on that luck. In the project, `test/runtests.jl` has eight tests in a `@testset`. Besides ones like these two, they check, among other things, that 14 days are read, that the first one has 3 and the maximum is 298, that the model's peak falls on the sixth day and that `fit` gives 1.67 and 0.44.

And now we can present what we have learned about the flu:

- **γ = 0.44**: the sick boys get better at a rate of 44% of them per day (over one whole day, about 36% do, because there are fewer and fewer left). A boy spends, on average, 1/0.44 ≈ 2.3 days in bed.
- **β = 1.67**: at first, when almost everybody is healthy, each sick boy infects 1.67 boys a day.
- **R₀ = β/γ ≈ 3.8**: in his 2.3 days of illness, each sick boy infects, at first, about 3.8 boys. This is the **basic reproduction number**. If it were less than 1, each sick boy would infect fewer than one, and the outbreak wouldn't take off.

`analysis.jl` does it all in one go: it reads the data, fits, writes the result, saves the plot and runs the tests.

```{literalinclude} ../datos/proyectos/flu/analysis.jl
:language: julia
```

```text
$ julia --project=. analysis.jl
β = 1.67, γ = 0.44, error = 4113.5
R₀ = 3.8; peak on day 6, with 288 sick boys
Plot saved in flu.svg
Test Summary: | Pass  Total  Time
Epidemic      |    8      8  0.4s
```

To play with the model, the Pluto notebook (chapter 24) puts β and γ on two sliders. When you move them, Pluto recalculates only the cells that depend on them: the simulation, the error and the plot. These are its cells:

```julia
begin
    using PlutoUI, Plots
    include(joinpath(@__DIR__, "src", "Epidemic.jl"))
    using .Epidemic
end

in_bed = read_data(joinpath(@__DIR__, "data", "boarding_school.csv"))

@bind β Slider(1.0:0.01:2.5, default = 1.67, show_value = true)

@bind γ Slider(0.2:0.01:0.8, default = 0.44, show_value = true)

I = simulate(β, γ, 14)

md"Error: **$(round(error2(β, γ, in_bed), digits = 1))** · R₀ = **$(round(β / γ, digits = 2))** · peak on day **$(argmax(I))**"

begin
    scatter(1:14, in_bed, label = "in bed (data)", xlabel = "day", ylabel = "boys")
    plot!(1:14, I, label = "SIR model", ylims = (0, 400))
end
```

You open it with `using Pluto; Pluto.run()` and by choosing `notebook.jl` in the project's folder. It has its own environment inside, with Plots 1.41.8 and PlutoUI 0.7.84, so it works the same on another computer.

::::{div}
:class: afondo
### 6 · The project, in depth

**A better minimum than the grid's.** The grid only tries hundredths. Optim (chapter 14) searches between them with the Nelder–Mead method, which moves a triangle of three pairs (β, γ) toward where the error goes down:

```julia
using Optim
r = optimize(p -> error2(p[1], p[2], in_bed), [1.67, 0.44], NelderMead())
Optim.minimizer(r)    # [1.6752587198847064, 0.44386470818177265]
Optim.minimum(r)      # 4086.1704103823727
```

It makes 97 calls to `error2` and brings the error down from 4,113.5 to 4,086.2, with β = 1.675 and γ = 0.444: the grid's hundredths were already almost the best. Starting far away, at (1.0, 0.3), it reaches the same place.

**Is one step a day too few?** `simulate` takes a single Runge–Kutta step per day. To check whether that is enough, you can solve the same model with OrdinaryDiffEq (chapter 15), which chooses the size of its steps to keep the error small:

```julia
using OrdinaryDiffEq
f!(du, u, p, t) = (du .= sir(u, p[1], p[2]))
prob = ODEProblem(f!, [762.0, 1.0, 0.0], (0.0, 14.0), (1.67, 0.44))
sol = solve(prob, Tsit5(), saveat = 1.0)
```

With `Tsit5`, OrdinaryDiffEq 7.8.1 takes 20 steps in the fourteen days, and its numbers of sick boys differ from those of `simulate` by fewer than 3 boys (the largest difference, on day 5: 213.2 compared with 210.4). Fitting with it and with Optim gives β = 1.6692 and γ = 0.4435: the same flu.

**The grid, on several cores.** Each pair (β, γ) is simulated without looking at the others, so the grid is like section 1 of chapter 25: work that splits up by itself. Each thread writes in its own box of `errors`, and nobody overwrites anybody:

```julia
function fit_threads(data, βs, γs)
    pairs = [(β, γ) for β in βs for γ in γs]
    errors = zeros(length(pairs))
    Threads.@threads for i in eachindex(pairs)
        errors[i] = error2(pairs[i]..., data)
    end
    e, i = findmin(errors)
    return (e, pairs[i]...)
end
```

With a grid in steps of two thousandths (226,051 pairs) and `julia -t 2`, on the test computer, `fit` took between 0.84 and 0.91 seconds and `fit_threads` took between 0.61 and 0.68: only 1.3 or 1.4 times as fast, not twice. The reason is the one from chapter 19: each simulation creates many small vectors, and both threads have to wait for the garbage collector, the part of Julia that frees memory nobody uses anymore. A version that stores S and I in two numbers instead of a vector doesn't create any: it took 0.10 seconds with one thread and 0.06 with two, 1.7 to 1.9 times as fast. First you fix the memory; then you split up the work. Both give the same minimum: β = 1.676, γ = 0.444.

**So that it works tomorrow.** The project's `Project.toml` says which packages it uses, with `[compat] Plots = "1.41"` and `julia = "1.13"`, and its `Manifest.toml` gives their exact versions. On another computer, `using Pkg; Pkg.activate("."); Pkg.instantiate()` installs exactly those versions (chapter 23). Paths are written with `joinpath(@__DIR__, …)`, from the file's folder, so that they work wherever you run it from. And the notebook stores its own `Project.toml` and its `Manifest.toml` inside.

**What we left out.** The file also has the convalescent boys, who were no longer in bed but hadn't gone back to class yet. A model with a fourth group, C, would use them. And an SEIR model would add the boys who have been infected but aren't contagious yet. Both are good projects to go on with.
::::

:::{admonition} The same idea in three languages
:class: seealso

The real fit, with a differential equation solved accurately (tolerances of 10⁻⁸ in Julia and Python) and Nelder–Mead to look for the minimum, checked in all three languages:

| | Julia | Python | R |
|---|---|---|---|
| The model | `ODEProblem(f!, u0, (0.0, 14.0), p)` | `solve_ivp(sir, (0, 14), u0, args = p)` | `ode(u0, 0:14, sir, p)` (deSolve) |
| Looking for the minimum | `optimize(err, [1.5, 0.5], NelderMead())` (Optim) | `minimize(err, [1.5, 0.5], method = "Nelder-Mead")` (SciPy) | `optim(c(1.5, 0.5), err)` (Nelder–Mead by default) |
| Result | β = 1.6692, γ = 0.4435, error 4,121.9 | β = 1.6692, γ = 0.4434, error 4,121.9 | β = 1.6692, γ = 0.4434, error 4,121.9 |

All three agree to about four digits. The numbers in section 4 are slightly different (error 4,113.5) because there the model takes a single Runge–Kutta step per day. What Julia adds isn't a different result: it is that the simulation written by hand, with loops, is already fast (9,211 simulations in hundredths of a second), without having to look for a library that does it for us. In Python and in R, a loop written by hand is usually much slower: chapter 19 measured it with a sum.
:::

## Connections

- **Reading data** (chapter 6): `split` and `parse`, with the `SubString`s that aren't numbers.
- **Functions and vectors** (chapters 2 and 5): `sir` receives and returns vectors, and `.-` and `.^` work out the error day by day.
- **Differential equations** (chapter 15): `take_step` is the `rk4` for the spring, with two more parameters.
- **Optimization** (chapter 14): the grid and Nelder–Mead look, as with the cardboard box, for the value that makes a number as small as possible.
- **Data and statistics** (chapter 16): the sum of the squared errors, the same idea as the least-squares line.
- **Tests, environments and notebooks** (chapters 22, 23 and 24): a project that somebody else can repeat, check and move with sliders.
- **Parallelism and performance** (chapters 19 and 25): splitting up the grid, and why you have to look at the memory first.

And then there is what the model doesn't explain. At the end of the outbreak, the data goes down faster than the model: the boys got out of bed sooner than γ says, and became convalescent. And if you let the model run for two months, 744 of the 763 boys end up infected, but only 512 were ever in bed. Perhaps some of them were infected without getting sick, or perhaps it is that the model assumes that everybody meets everybody, and a boarding school isn't like that. A simple model that is wrong in specific places is useful: it tells you where to look.

## What is still missing

To write `sir`, we worked out by hand how much each group changes. And Runge–Kutta, Newton (chapter 14) and almost all scientific computing need derivatives, which we have always found by hand or with a package. But in chapter 20 we saw that, for Julia, an expression like `:(β * S * I / N)` is a tree that a program can go through and change. Could a program of ours **differentiate it**, as we do in class, rule by rule? And check whether a student has differentiated correctly? That is project 2.

## Exercises

1. **A coarser grid.** Fit with `fit(in_bed, 1.0:0.1:2.5, 0.2:0.1:0.8)`, in steps of a tenth. Which pair wins? How much larger is its error than the one for the grid of hundredths?
2. **The other reading.** Fit with `other`, the transcription from section 1. Do β and γ change? And the error?
3. **Days in bed.** With γ = 0.44, how many days does a sick boy spend in bed, on average? And with γ = 0.5?
4. **The end of the outbreak.** Take 60 steps of `take_step` from `[762.0, 1.0, 0.0]`, with β = 1.67 and γ = 0.44. How many boys end up in R, the ones who were infected at some point? Compare it with the 512 who were in bed.
5. **Half of them, vaccinated.** If half of the boys had been vaccinated, the outbreak would start with 381 healthy boys, 1 sick one and 381 “recovered”, who can't be infected. Simulate 30 days from `[381.0, 1.0, 381.0]`. On which day is the peak, and with how many sick boys? How many are infected in all?
6. **One more test.** Without recoveries, with γ = 0, the number of sick boys can never go down. Write a test with `diff` and `all` that checks it for `simulate(1.67, 0.0, 14)`.

::::{div}
:class: afondo
7. **From far away.** Fit with Optim starting at `[1.0, 0.3]`. Does it reach the same minimum as starting at `[1.67, 0.44]`?
8. **The grid in threads.** Write `fit_threads` as in the “In depth” section and check, with `julia -t 2`, that it gives the same as `fit` with the grid of hundredths. Why don't you need a `lock` or an `Atomic`?
::::

## Answers

1. β = 1.7, γ = 0.5 wins, with an error of 7,972.6: almost twice 4,113.5. With tenths, the grid can't see the true minimum, which is between them; and since β and γ compensate for each other (if both go up, R₀ changes little), it goes to another pair.
2. They don't change: β = 1.67, γ = 0.44 wins again. The error is 4,221.1, a bit larger: the same curve follows `other` a little less well.
3. 1/γ: with γ = 0.44, 1/0.44 ≈ 2.27 days; with γ = 0.5, 2 days.
4. `u` ends up at `[18.86, 2.8e-7, 744.14]`: about 744 boys are infected and about 19 are never infected. That is many more than the 512 who were in bed: see the connections.
5. The peak comes on day 14, with 52 sick boys, instead of on day 6 with 288. In all, about 288 boys are infected (`u[3]` ends up at about 669, minus the 381 who were vaccinated), instead of 744. Each sick boy meets half as many healthy ones, and R₀ goes, in practice, from 3.8 to 1.9: the outbreak is slower and smaller. If it went below 1, there would be no outbreak.
6. `@test all(diff(simulate(1.67, 0.0, 14)) .>= 0)` passes. `diff` gives the differences between each day and the one before; without recoveries, none of them is negative. At the end, almost everybody is sick: 762.999.

::::{div}
:class: afondo
7. Yes: `[1.675258551052277, 0.44386460665693456]`, with an error of 4,086.17, the same as from `[1.67, 0.44]` in the first digits. Here the error has a single valley; in other problems, starting somewhere else can lead to a different minimum.
8. It gives `(4113.470600941394, 1.67, 0.44)`, the same. You don't need to protect anything because each pass writes in its own box, `errors[i]`, and reads data that nobody changes: it is section 4 of chapter 25. `findmin` comes afterward, when all the threads have finished.
::::
