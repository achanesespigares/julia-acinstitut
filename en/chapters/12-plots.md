---
title: Plots
subtitle: "A plot is an object: you create it, you change it and, when it is shown, it is drawn"
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Linear algebra* you solved the system of the notebooks and pens with a slash: `[2 1; 4 3] \ [5, 11]` gives `[2.0, 1.0]`. Each equation in a system with two unknowns is a line, and the solution is the point where they cross.

Until now, everything Julia has shown you has been numbers and text in the console. This chapter is the first one that makes drawings.

## The question

How do you draw a student's grades in Julia, or the two lines of a system? And what is a plot to Julia: a drawing that appears on the screen, or a value that is stored in a variable, like a vector?

## The idea

You make plots with the **Plots** package. It doesn't come with Julia: you install it once, with `using Pkg; Pkg.add("Plots")`, and then you load it with `using Plots`, like LinearAlgebra in the previous chapter.

`plot(x, y)` draws a **series**: the points `(x[1], y[1])`, `(x[2], y[2])`… joined by a line. `scatter(x, y)` draws the same points, separately. You adjust what is drawn with keyword arguments, like the ones in *Functions*: `label`, `title`, `xlabel`, `color`…

What matters is what happens in memory. `plot` creates a value, a `Plots.Plot`, which stores the series and how to draw them. `plot!` adds a series to a plot that already exists. It has a `!` because it changes the plot, just as `push!` changes a vector.

:::{important} A plot is a value
`p = plot(x, y)` doesn't draw anything: it creates the plot and stores it in `p`, just as `v = [1, 2]` stores a vector. Julia draws it when it **shows** it: when you type `p` by itself, or when a line that isn't an assignment gives a plot, such as `plot(x, y)` or `plot!(p, x, z)`. Showing a plot means drawing it.
:::

## Building it

### 1 · From the data to the drawing

:::{tip} Predict
Line 4 is `plot(exam, ana)`, without assigning the result to any variable. What will Julia print in the console?
:::

```{code-cell} julia
using Plots
exam = 1:3
ana = [9.0, 6.5, 7.0]
plot(exam, ana)
p = plot(exam, ana, label = "Ana", title = "Ana's grades", xlabel = "exam", ylabel = "grade")
p
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/12-plots-1.json","config":{"etiqueta":"plot","idea":"plot(x, y) joins the points (x[i], y[i]) with a line. It creates a plot, a value you can store in a variable. Julia draws it when it shows it.","titulo":"Ana's grades"}}
```

Nothing appears in the console. Line 4 gives a plot, and to Julia, showing a plot means drawing it: in the REPL it opens in a window; in this book, in the “Plot” box. These are Ana's three exams, `(1, 9.0)`, `(2, 6.5)` and `(3, 7.0)`, joined by a line.

Look at what Plots has decided on its own. The series is called `y1`, because you haven't given it a name. The axes go a little beyond the data, so that the points aren't right up against the edge. And it has chosen the tick marks on the x axis (1.0, 1.5, 2.0…) itself, looking for round numbers.

Line 5 creates another plot, now with a name (`label`), a title and names for the axes, and stores it in `p`. In memory, `p` appears: a `Plots.Plot{Plots.GRBackend}` with one series, but it isn't drawn: the line is an assignment. It is drawn on line 6, when you type `p` by itself, just as typing a vector by itself shows it in the console.

### 2 · Adding to the same plot

:::{tip} Predict
`q = p` comes before `plot!`. After line 7, how many series will `q` have?
:::

```{code-cell} julia
using Plots
exam = 1:3
ana = [9.0, 6.5, 7.0]
biel = [7.5, 3.0, 8.5]
p = plot(exam, ana, label = "Ana")
q = p
plot!(p, exam, biel, label = "Biel")
r = plot(exam, biel, label = "Biel alone")
p
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/12-plots-2.json","config":{"etiqueta":"plot!","idea":"plot! adds a series to a plot that already exists: it changes it, it doesn't make a new one. Two names can be the same plot, just as two names can be the same vector.","titulo":"Ana and Biel"}}
```

`q = p` doesn't copy the plot: `q` is **another name** for the same object, like `b = a` with the vectors in *Vectors and ranges*. That is why, when `plot!(p, exam, biel, …)` adds Biel's series to it, `q` has it too: they are the same plot, with 2 series. Each series takes a color from Plots's palette, in order: the first, blue; the second, orange.

`plot!` returns the changed plot, and since the line isn't an assignment, Julia shows it: it is drawn, now with both lines.

`r = plot(…)`, without `!`, creates a **new** plot and doesn't touch `p`. It is the convention from *Functions*: `sort` gives a new vector and `sort!` changes the one you give it; `plot` gives a new plot and `plot!` changes the one you give it.

### 3 · Separate points and the current plot

:::{tip} Predict
Line 5 is `plot!(hours, grade, …)`, without saying which plot to add to. Will `g` change?
:::

```{code-cell} julia
using Plots
hours = [1, 2, 3, 4, 5, 6]
grade = [4.5, 5.0, 6.5, 6.0, 8.0, 8.5]
g = scatter(hours, grade, label = "students", xlabel = "hours of study", ylabel = "grade", markersize = 6)
plot!(hours, grade, color = :gray, linestyle = :dash, label = "")
title!("More hours, better grades")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/12-plots-3.json","config":{"etiqueta":"scatter · the current plot","idea":"scatter draws separate points. plot! and title! without a plot in front change the current plot: the last one that was made or changed.","titulo":"Hours of study and grades"}}
```

`scatter` draws the six points without joining them: each one is a student, with their hours of study and their grade. `markersize = 6` makes them a little bigger than the usual size, 4.

Line 5 doesn't name any plot, and even so it changes `g`. Plots remembers which one is the **current plot**, the last one that was made or changed, and `plot!` without a plot in front adds to that one. It is convenient when you work with a single plot, but it is hidden memory: if you had made another plot in between, the dashed line would have ended up in that one. With several plots, it is better always to name the one you are changing.

`label = ""` leaves the line without a name, and that is why it doesn't appear in the legend. `color = :gray` and `linestyle = :dash` use symbols, like the columns of a table in *Data tables*. `title!` also changes the current plot, and since the line isn't an assignment, Julia draws it again.

### 4 · Two equations, two lines

:::{tip} Predict
`l1` and `l2` are the two equations of the notebooks system, solved for y. At what point will the two lines cross?
:::

```{code-cell} julia
using Plots
x = [0, 1, 2, 3]
l1 = 5 .- 2 .* x
l2 = (11 .- 4 .* x) ./ 3
s = [2 1; 4 3] \ [5, 11]
p = plot(x, l1, label = "2x + y = 5")
plot!(p, x, l2, label = "4x + 3y = 11")
scatter!(p, [s[1]], [s[2]], label = "solution", markersize = 7)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/12-plots-4.json","config":{"etiqueta":"what Linear algebra left open","idea":"Each equation in a system with two unknowns is a line. To draw it, you solve for y and calculate it with the dot for several values of x. The solution is the point where the lines cross.","titulo":"The notebooks system, drawn"}}
```

To draw `2x + y = 5` you solve for y, `y = 5 − 2x`, and calculate it for each `x` with the dot: `5 .- 2 .* x` gives `[5, 3, 1, -1]`. The second equation, `4x + 3y = 11`, gives `y = (11 − 4x) / 3`. There you get decimals such as `3.6666666666666665`: it is `11/3`, rounded as in *Julia as a calculator*.

`s = [2 1; 4 3] \ [5, 11]` is the solution from the previous chapter, `[2.0, 1.0]`. `scatter!` adds it to the plot as a separate point, and in the drawing it is just where the two lines cross. The backslash and the drawing tell the same story: the notebook costs €2 and the pen €1.

Two points are enough for a line, so four values of `x` are more than enough. For a curve, on the other hand, you need many more.

### 5 · Many series at once: the columns

:::{tip} Predict
You give `plot` a matrix with two columns, `[square cube]`. How many lines will it draw?
:::

```{code-cell} julia
using Plots
x = range(-2, 2, length = 41)
square = x .^ 2
cube = x .^ 3
p = plot(x, [square cube], label = ["x²" "x³"], linewidth = 2)
ylims!(p, -4, 4)
p
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/12-plots-5.json","config":{"etiqueta":"one series per column","idea":"A curve is many points joined by short lines. If y is a matrix, plot draws one series for each column, and an attribute written as a row gives a value to each one.","titulo":"The parabola and the cubic"}}
```

`range(-2, 2, length = 41)` gives 41 numbers from −2 to 2, in steps of 0.1. With the dot, `x .^ 2` and `x .^ 3` calculate the parabola and the cubic at all of them. Joined by such short lines, the 41 points look like a curve: a curve in a plot is nothing more than that.

`[square cube]` is a 41 × 2 matrix, and `plot` draws **one series per column**: two lines. The labels are written as a row, `["x²" "x³"]`, without commas, so that each column takes its own. It is the same idea as in *Matrices*: a matrix is stored and gone through by columns.

`ylims!(p, -4, 4)` sets the limits of the y axis. The cubic reaches −8 and 8, but now it is cut off at −4 and 4, and you can see the parabola better. On the y axis, with the limits set, Plots no longer leaves the margin from section 1.

::::{div}
:class: afondo
### 6 · Who does the drawing: backends and files

**Plots doesn't draw.** Plots is only a front end: it describes the plot (the series, the colors, the axes) and hands the work over to a **backend**. The default one is GR, the one all the plots in this chapter have used. With `plotlyjs()` (and the PlotlyJS package installed) you switch to PlotlyJS, which makes interactive plots in a window of their own, and there are others, such as UnicodePlots, which draws with text characters in the console itself. The same `plot(x, y)` works for all of them. That is why the type of the plot is `Plots.Plot{Plots.GRBackend}`: the backend goes between the braces.

**Saving a plot.** `savefig(p, "grades.png")` saves it as an image, and the format comes from the extension: `.png`, `.svg` or `.pdf`. The plots in this book are SVG, which looks sharp at any size. With the first plot from section 1, on the computer this book was written on, the PNG took up 13,753 bytes, the SVG 24,071 and the PDF 5,438.

**Drawing a function.** `plot(sin, 0, 2π)` draws the sine function without you calculating the points: Plots chooses them, closer together where the curve bends more. On the computer this book was written on, it chose 103. It is convenient, but it hides what is being drawn; with `x = range(0, 2π, length = 100)` and `plot(x, sin.(x))`, you choose the points.

**The first time takes a while.** Installing Plots downloads and prepares more than a hundred packages: on the computer this book was written on, `Pkg.add("Plots")` took about 3 minutes. After that, `using Plots` took 1.7 seconds, the first plot (with its file) 0.3 seconds and the second 0.03. Julia compiles each function the first time you use it, and from then on it is fast. You will see this up close in *Performance*.

**How Plots chooses the axes.** It takes the smallest and the largest value of the data, and leaves a margin of 3% of the range on each side. It chooses the marks with Wilkinson's algorithm, which scores each option: between 4 and 8 marks, round numbers (1, 5, 2, 2.5 and 3 times a power of 10, in that order of preference), that don't go off the axis and, better still, that include 0. That is why the axis for Ana's exams has marks every 0.5 (1.0, 1.5, 2.0…): with a mark at every whole number there would have been only three.

**A curiosity.** Plots accepts many shortcuts for the shapes of the points: `:rect` is a square, `:diamond` a diamond and `:utriangle` a triangle. But watch out for `marker = :o`: it isn't a circle but an **octagon**. The circle is `:circle`.

**And in the lab.** The lab calculates the same things as Plots before it draws: the points of each series, the colors of the palette, the limits of the axes and their marks, with the same algorithm. We checked it with 1,800 random plots: in the ones it calculated, it matched Julia in everything. The lab does the drawing itself, so it looks like the one from Plots, but it isn't identical pixel for pixel. It understands `plot`, `scatter`, `plot!`, `scatter!`, `title!`, `xlabel!`, `ylabel!`, `xlims!` and `ylims!`, with the attributes from this chapter. Bars and histograms come in the next chapter, *Probability and simulation*. Functions drawn directly, 3D plots, animations and `savefig` are in the cloud, which has the complete Julia.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia (Plots) | Python (matplotlib) | R |
|---|---|---|---|
| A line | `plot(x, y)` | `plt.plot(x, y)` | `plot(x, y, type = "l")` |
| Separate points | `scatter(x, y)` | `plt.scatter(x, y)` | `plot(x, y)` |
| Add to the same plot | `plot!(p, x, z)` | `plt.plot(x, z)` again | `lines(x, z)` or `points(x, z)` |
| Title and axes | `title = "…"`, `xlabel = "…"` | `plt.title("…")`, `plt.xlabel("…")` | `main = "…"`, `xlab = "…"` |
| Save | `savefig(p, "a.png")` | `plt.savefig("a.png")` | `png("a.png")`, the plot and `dev.off()` |

In matplotlib, `plt.plot` always draws on the current figure, like `plot!` without a name in Julia: it is the same hidden memory. In R, `plot` draws right away, and whatever comes next (`lines`, `points`) is painted on top; you aren't left with a value you can change. R's ggplot2 package is more like Plots: a plot is an object, and `+ geom_line()` adds a layer to it.
:::

## Connections

- The keyword arguments from *Functions* (`label = "Ana"`) are the attributes of a plot. And the `!` convention from *Functions* is what separates `plot` from `plot!`.
- `q = p` doesn't copy the plot, just as `b = a` doesn't copy a vector in *Vectors and ranges*. A `Plots.Plot` is a mutable object, like the ones in *Your own types*.
- The dot from *Indexing, filters and the dot* calculates a whole curve at once: `x .^ 2`.
- One series per column is the column order from *Matrices*.
- The point where two lines cross is the solution `A \ b` from *Linear algebra*.
- The first plot is slow and the ones after it aren't: that is Julia's compilation, which you will see in *Performance*.

## What is still missing

There wasn't much data in this chapter, and you typed it in yourself: three exams, six students. What if it were a thousand grades, or the results of rolling a die ten thousand times? You would have to generate them at random, and to see how they are spread out, joining points isn't enough: you need a histogram, which counts how many fall in each interval. That is the next chapter, *Probability and simulation*.

## Exercises

1. **Carla's grades.** Draw Carla's grades, `[10.0, 8.0, 9.5]`, on exams 1, 2 and 3, with her name in the legend and the title “Carla's grades”. Store the plot in `p` and show it.

2. **And Dani's.** Add Dani's grades, `[5.5, 6.0, 4.0]`, to `p` with `plot!`. How many series does it have now? Between which values does the y axis go?

3. **Without lines.** Draw Carla's grades with `scatter` instead of `plot`. What changes in the drawing? And in memory?

4. **The movie tickets.** The system from exercise 1 in *Linear algebra* was `4x + 2y = 32` and `x + y = 10`. Solve both equations for `y`, draw the two lines for `x = [0, 2, 4, 6, 8, 10]` and use `scatter!` to mark the point where they cross.

5. **Parallel lines.** Draw `2x + y = 5` and `4x + 2y = 6` for `x = [0, 1, 2, 3]`. Do they cross? What does `det([2 1; 4 2])` give?

6. **Predict.** What do the last two lines print?

   ```julia
   using Plots
   p = plot([1, 2, 3], [4, 5, 6])
   q = plot!(p, [1, 2, 3], [6, 5, 4])
   q === p
   println(q)
   ```

::::{div}
:class: afondo
7. **Three files.** In the cloud or on your computer, save the plot from exercise 1 as `carla.png`, `carla.svg` and `carla.pdf` with `savefig`. Use `filesize` to compare how much space they take up. Enlarge the three images a lot: which one looks blurry?

8. **How many points?** In the cloud or on your computer, draw `plot(sin, 0, 2π)` and, next to it, `x = range(0, 2π, length = 5)` and `plot(x, sin.(x))`. Why does the second one look so jagged? How many points does the first one use? (Hint: `length(p[1][1][:x])`, where `p` is the plot.)
::::

## Answers

1. `p = plot(1:3, [10.0, 8.0, 9.5], label = "Carla", title = "Carla's grades")` and, on the next line, `p`. The line with `plot` doesn't draw anything, because it is an assignment; `p` by itself draws it.
2. `plot!(p, 1:3, [5.5, 6.0, 4.0], label = "Dani")`. The plot has 2 series, and Dani's is orange, the second color in the palette. The data goes from 4.0 to 10.0, and with the margin of 3% on each side, the y axis goes from 3.82 to 10.18, with marks at every whole number from 4 to 10.
3. `scatter(1:3, [10.0, 8.0, 9.5], label = "Carla")` draws the three points without joining them. In memory, the plot still has one series, but now it is made of separate points: each point is a circle (`:circle`) and the series has no line.
4. The lines are `y = 16 − 2x` and `y = 10 − x`: `a = 16 .- 2 .* x`, `n = 10 .- x`, `p = plot(x, a, label = "4x + 2y = 32")`, `plot!(p, x, n, label = "x + y = 10")` and `scatter!(p, [6], [4], label = "(6, 4)")`. They cross at `(6, 4)`: the adult ticket costs €6 and the child ticket €4, just as `[4 2; 1 1] \ [32, 10]` says.
5. The lines are `y = 5 − 2x` and `y = 3 − 2x`: they have the same slope, −2, and never cross. That is why the system has no solution, and `det([2 1; 4 2])` gives `0.0`.
6. `q === p` gives `true`: `plot!` returns the same plot it has changed, not a new one. `println(q)` prints `Plot{Plots.GRBackend() n=2}`, the plot as text: a GR plot with 2 series.

::::{div}
:class: afondo
7. With the first plot from section 1, on the computer this book was written on, the PNG took up 13,753 bytes, the SVG 24,071 and the PDF 5,438; with Carla's you will get similar figures. The PNG is a grid of pixels: when you enlarge it, it looks blurry. The SVG and the PDF store the lines and the letters as shapes, and they look sharp at any size.
8. With 5 points, the lines that join them are long and you notice the corners: between 0 and 2π, the sine bends much more than five points can show. `plot(sin, 0, 2π)` chose 103 points on the computer this book was written on, closer together where the curve bends more. It is the same as in section 5: a curve is many points.
::::
