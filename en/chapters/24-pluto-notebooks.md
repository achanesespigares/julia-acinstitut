---
title: Reactive notebooks with Pluto
subtitle: A notebook that knows which cell depends on which, and that recalculates only what uses the cell you change
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

Every program in the book runs from top to bottom, one line after another, and if you change a line near the beginning you have to run it all again. The end of *Environments and packages* suggested another way of working: a program that knows what depends on what, and that recalculates only what uses the line you change. That is what **Pluto** does, a notebook for Julia. Building it takes something you already know from *Metaprogramming*: code can be read as data, a tree of expressions, without running it.

## The question

A notebook is a list of pieces of code, the **cells**, that run when you want them to. What happens if you change a cell and don't run the others again? How can a program know, without running anything, which cells use what another one defines? In what order do they have to be recalculated? And what rules does it take for the answer to always be the same?

## The idea

Each cell **defines** a name and **uses** others. Reading its code as a tree tells you which ones, without running it. If a cell uses a name that another one defines, it depends on that one: those dependencies are arrows between cells, and all of them together form the notebook's **graph**.

With the graph, a notebook becomes **reactive**. When you change a cell, that cell and all the ones that depend on it are recalculated, each one after the ones it uses. What you see on the screen always matches the code that is written.

:::{important} What you can see and what you can't
Pluto opens in your computer's browser and can't run inside the viewer. So the viewers build **a small Pluto**, in Julia, with the same ideas: read the cells, make the graph, recalculate in order and check its rules. The real Pluto is in the “In depth” section, with what it gave on the test computer.
:::

## Building it

### 1 · A notebook from top to bottom

:::{tip} Predict
The three cells run in order. Then the first one changes to `x = 5` and **only that one** runs. What will `y` and `z` be?
:::

```{code-cell} julia
cells = ["x = 2", "y = x + 1", "z = 10 * y"]
for c in cells
    eval(Meta.parse(c))
end
(x, y, z)
cells[1] = "x = 5"
eval(Meta.parse(cells[1]))
(x, y, z)
for c in cells
    eval(Meta.parse(c))
end
(x, y, z)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/24-pluto-notebooks-1.json","config":{"etiqueta":"cells · eval · hidden state","idea":"A notebook is a list of cells. If you change one and run it by itself, the ones that depended on it keep their old values: that is hidden state.","titulo":"A notebook from top to bottom"}}
```

The notebook is a vector of strings, one per cell. Running a cell is what you saw in *Metaprogramming*: `Meta.parse` turns the text into an expression and `eval` runs it. The first time, the loop runs them all in order, and `(x, y, z)` is `(2, 3, 30)`.

Then the first cell changes, and only that one runs. `x` becomes 5, but `y` and `z` are still 3 and 30: they were calculated with the earlier `x`, and nobody has run them again. The notebook shows three results that don't match its code: with `x = 5`, `y` should be 6. This is **hidden state**: what is in memory depends on which cells you ran and in what order, and you can't see that on the screen.

The easy way out is the one at the end: run all the cells again, from top to bottom. With three cells that costs nothing; with a notebook that takes minutes on each cell, it costs a lot. What you would need is to know which cells use `x`, so as to run only those.

### 2 · What each cell defines and uses

:::{tip} Predict
`read_cell("w = sqrt(x^2 + x * y)")` says which name the cell defines and which names it uses. Will `sqrt` and `+` be in the list? How many times will `x` be there?
:::

```{code-cell} julia
function add_names!(found, ex)
    if ex isa Symbol
        push!(found, ex)
    elseif ex isa Expr
        start = ex.head == :call ? 2 : 1
        for a in ex.args[start:end]
            add_names!(found, a)
        end
    end
    return found
end
function read_cell(cell)
    ex = Meta.parse(cell)
    return ex.args[1], unique(add_names!(Symbol[], ex.args[2]))
end
read_cell("x = 2")
read_cell("y = x + 1")
read_cell("w = sqrt(x^2 + x * y)")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/24-pluto-notebooks-2.json","config":{"etiqueta":"Meta.parse · Expr · recursion","idea":"A cell is code, and code is a tree. Going through it tells you which name the cell defines and which names it uses, without running it.","titulo":"What each cell defines and uses"}}
```

A cell like `y = x + 1` is, for Julia, an expression with head `:(=)` and two arguments: what is on the left, the symbol `:y`, which is what the cell **defines**, and what is on the right, the expression `x + 1`, where the names it **uses** are. `read_cell` separates the two parts; to find the names on the right, `add_names!` goes through its tree.

`add_names!` is **recursive**, like the tree. If what it receives is a symbol, it is a name, and it writes it down. If it is an expression, it looks at each of its arguments with the same function. If it is anything else, such as the number `1`, it does nothing. In a call, such as `x + 1`, which is `+(x, 1)`, the first argument is the function, `:+`, and `add_names!` skips it: it starts at the second one. That is why `sqrt`, `+`, `^` and `*` don't appear for `w = sqrt(x^2 + x * y)`, only `x` and `y`.

`x` appears twice in the tree, in `x^2` and in `x * y`, and `unique` keeps each name once, in the order in which it appears. For `x = 2`, the list is `Symbol[]`: an empty vector of symbols, because the cell doesn't use anything.

None of this runs the cell: `read_cell` knows that `y = x + 1` uses `x` without needing `x` to exist. Pluto does the same with all its cells before it runs any of them.

### 3 · The dependency graph

:::{tip} Predict
Cell 1 defines `x`. Which cells use `x` and will have to be recalculated when it changes? And when cell 4 changes?
:::

```{code-cell} julia
cells = ["x = 2", "y = x + 1", "z = 10 * y", "w = x + z"]
defines = [:x, :y, :z, :w]
uses = [Symbol[], [:x], [:y], [:x, :z]]
after = [findall(u -> d in u, uses) for d in defines]
for i in eachindex(cells)
    println(defines[i], " → ", after[i])
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/24-pluto-notebooks-3.json","config":{"etiqueta":"defines · uses · graph","idea":"If a cell uses a name that another one defines, it depends on it. Those arrows form the notebook's graph: they say what has to be recalculated when each cell changes.","titulo":"The dependency graph"}}
```

The notebook now has four cells. `defines` and `uses` are what `read_cell` would give for each one: the name it defines and the list of the ones it uses. `uses` is a **vector of vectors**: each box is another vector, of symbols.

For each name `d`, `findall(u -> d in u, uses)` looks for the cells whose list of names contains it. Those are the cells that **depend** on the one that defines `d`: the ones that will have to be recalculated when it changes. The comprehension does that search with the four names, and `after` stores the four answers, another vector of vectors:

- after cell 1, which defines `x`, come cells 2 and 4;
- after 2, which defines `y`, comes 3;
- after 3, which defines `z`, comes 4;
- and after 4, none: `Int64[]`, because nobody uses `w`.

Each pair such as “cell 1 goes before cell 2” is an arrow, from the cell that defines to the one that uses. With all the arrows, the notebook is a **graph**: points (the cells) joined by arrows (the dependencies). `after` is the most common way of storing one in programming, an **adjacency list**: for each point, the list of points its arrows lead to.

### 4 · Reacting

:::{tip} Predict
Change cell 1 to `x = 5`. In what order will the others have to be recalculated? Can cell 4 go before cell 3?
:::

```{code-cell} julia
function affected(i, after, order = Int[])
    for j in after[i]
        if !(j in order)
            affected(j, after, order)
        end
    end
    pushfirst!(order, i)
    return order
end
cells = ["x = 2", "y = x + 1", "z = 10 * y", "w = x + z"]
after = [[2, 4], [3], [4], Int[]]
for c in cells
    eval(Meta.parse(c))
end
(x, y, z, w)
cells[1] = "x = 5"
order = affected(1, after)
for i in order
    eval(Meta.parse(cells[i]))
end
(x, y, z, w)
affected(3, after)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/24-pluto-notebooks-4.json","config":{"etiqueta":"depth-first search · order","idea":"When you change a cell, that cell and all the ones that depend on it, directly or indirectly, are recalculated, each one after the ones it uses. The notebook brings itself up to date.","titulo":"Reacting"}}
```

When cell 1 changes, it isn't enough to recalculate the ones that use it directly, 2 and 4: cell 3 uses `y`, which comes from 2, so it changes as well. And the order matters. Cell 4 uses `x` and `z`, and if it were recalculated before 3 it would use the old `z`: it has to go **after all the ones it uses**.

`affected` finds both things at once with a **depth-first search**, a way of going through a graph that follows each arrow to the end before coming back. For cell `i`, it first calls `affected` with each cell after it that isn't in `order` yet; once all of those have been written down, together with the ones after them, it puts `i` at the **front** of the list, with `pushfirst!`. That way, each cell goes before all the ones that depend on it. From 1, the call goes down to 2, from there to 3 and to 4, which has nothing after it and is written down first; then, on the way back, 3, 2 and 1 are written down in front: `[1, 2, 3, 4]`. When cell 1 looks at its other arrow, the one that goes to 4, 4 is already in `order` and isn't repeated. A list like this, in which each point goes before all the ones its arrows lead to, is a **topological order** of the graph.

Recalculating in that order brings the whole notebook up to date: `(5, 6, 60, 65)`, the same as if everything had been run from top to bottom with `x = 5`. But only what depended on the changed cell has been recalculated: `affected(3, after)` is `[3, 4]`, because cells 1 and 2 don't use `z`. This is what Pluto does every time you change a cell.

`order = Int[]`, the default argument, creates a new vector in each call that doesn't give one. The inner calls do give it, `affected(j, after, order)`: that way they all work on the same vector, the one from the outer call, and fill it in together (as in *Memory: copies and views*).

### 5 · Pluto's two rules

:::{tip} Predict
Cells 3 and 4 both define `z`. Cells 1 and 2 each use what the other one defines. What value should `z` have? And which of the first two do you start with?
:::

```{code-cell} julia
function reaches(i, target, after, seen = Int[])
    for j in after[i]
        j == target && return true
        if !(j in seen)
            push!(seen, j)
            reaches(j, target, after, seen) && return true
        end
    end
    return false
end
cells = ["x = y + 1", "y = 2x", "z = 3", "z = 4"]
defines = [:x, :y, :z, :z]
uses = [[:y], [:x], Symbol[], Symbol[]]
for d in unique(defines)
    count(==(d), defines) > 1 && println("Multiple definitions for ", d)
end
after = [findall(u -> d in u, uses) for d in defines]
cycle = [i for i in eachindex(cells) if reaches(i, i, after)]
println("Cyclic references among ", join(defines[cycle], " and "))
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/24-pluto-notebooks-5.json","config":{"etiqueta":"one definition per name · no cycles","idea":"For the graph to always say what value each name has, Pluto sets two rules: each name is defined in a single cell, and no cell can depend, along a path of arrows, on itself.","titulo":"Pluto's two rules"}}
```

This notebook breaks the two rules that make Pluto work.

**Each name, in a single cell.** If two cells defined `z`, the value of `z` would depend on which one ran last, and that is exactly the hidden state from section 1. Pluto doesn't allow it. The loop counts how many times each name appears in `defines`, with the `count(==(d), …)` from *Probability and simulation*, and warns with the same message as Pluto: `Multiple definitions for z`.

**No cycles.** `x` uses `y`, and `y` uses `x`: following the arrows, cell 1 leads to 2, and 2 leads back to 1. A path that returns to the beginning is a **cycle**, and with one there is no possible order: neither of the two can go before the other. `reaches(i, target, after)` looks for a path of arrows from cell `i` to cell `target`, with another depth-first search; `seen` keeps the cells already visited, so as not to go around forever. `reaches(i, i, after)` asks whether from a cell you can get back to that same cell. Cells 1 and 2 are in the cycle; 3 and 4 aren't.

`j == target && return true` is the short form from *Errors and testing* (`condition && throw(…)`), now with `return`: if the condition is true, the function ends there and returns `true`; if not, it goes on.

In Pluto, both things are errors that show up in the cells involved, with the same text that this program writes (on the test computer, `Cyclic references among y and x`: the order of the names doesn't matter). And with both messages Pluto suggests the same fix: putting the definitions together in a single cell, with a `begin … end` block.

::::{div}
:class: afondo
### 6 · Pluto, in depth

**Installing it and opening it.** Pluto is a package, like the ones in *Environments and packages*: `import Pkg; Pkg.add("Pluto")`, and then `import Pluto; Pluto.run()`. Julia opens the browser and writes `Opening http://localhost:1234/?secret=… in your default browser... ~ have fun!` (if it can't open it, it writes `Go to http://localhost:1234/?secret=… in your browser to start writing ~ have fun!`): the notebook is a web page, served by your own computer, and the cells run in the Julia in that terminal window (`Ctrl+C` stops it). On the test computer, on November 22, 2026, this installed Pluto 1.1.0 and PlutoUI 0.7.84 with Julia 1.13.4.

**Pluto reacts like the one in section 4.** With the four cells from section 4 loaded in Pluto, its results were `2`, `3`, `30` and `32`. After changing the first one to `x = 5` and running **only that one**, Pluto recalculated the others: `5`, `6`, `60` and `65`. With the cells written backward on the page (`z = 10 * y` at the top, `x = 2` at the bottom) it gave `30`, `3` and `2`: the order on the page doesn't matter, only the graph does. With two cells `z = 3` and `z = 4`, both gave `Multiple definitions for z`, followed by `Combine all definitions into a single reactive cell using a begin ... end block.`; and a third one, `z + 1`, gave `UndefVarError`, because `z` never came to exist.

**One cell, one thing.** Because of those rules, a cell in Pluto is usually a single line, with a single definition. If you need several lines, you put them together with `begin … end`, and the cell defines all the names it has inside. With `let … end`, on the other hand, the names inside are local (as in *Deciding and repeating*) and the cell only gives its value.

**What Pluto doesn't see.** Pluto reacts to what a cell **defines** with `=`, not to what it **changes** in place. With `v = [1, 2, 3]`, `s = sum(v)` and a third cell `push!(v, 4)`, the vector ended up as `[1, 2, 3, 4]` but `s` stayed at `6`: `push!` uses `v`, but doesn't define it, so the cell with `s` isn't recalculated. It is hidden state again, through the back door. The rule: create a new value instead of changing an old one, `v2 = [v; 4]`, or make the changes in the same cell that defines it.

**Functions count too.** The real Pluto reads the cells with a package of its own, ExpressionExplorer, and doesn't skip the names of functions, as `add_names!` does. For `w = sqrt(x^2 + x * y)`, it found that the cell defines `w` and uses `x`, `y`, `sqrt`, `+`, `^` and `*`. No cell defines Julia's functions, so they don't add any arrows. But if a cell defines `f(x) = 2x`, the cells that call `f` depend on it, and are recalculated if you change it.

**A slider.** The package PlutoUI has controls for the page: `@bind n Slider(1:10)` draws a slider, and every time you move it, `n` changes and the cells that use `n` are recalculated, for example `square = n^2`. The graph in section 4 does the same thing, every time you move the control.

**The notebook file.** A Pluto notebook is saved as a normal Julia program, `notebook.jl`. It starts with `### A Pluto.jl notebook ###` and `# v1.1.0`, and before each cell there is a line `# ╔═╡` with its identifier. The cells are saved in the order of the graph, not in the order of the page: `x = 2`, `y = x + 1` and `z = 10 * y`, even if on the page they are backward. The order of the page goes at the end, in a list, `# ╔═╡ Cell order:`. That is why `julia notebook.jl` runs the notebook as a program, from top to bottom, without Pluto. And with a `@bind` inside, the file includes a mock version of `@bind` that gives the variable the initial value of the control.

**Its environment, inside.** When you write `using PlutoUI` in a cell, Pluto installs the package, and saves two more cells in the file itself: `PLUTO_PROJECT_TOML_CONTENTS`, with the notebook's `Project.toml` (`PlutoUI = "~0.7.84"` in its `[compat]`: with `~`, Pkg accepts from 0.7.84 up to 0.8.0, not included), and `PLUTO_MANIFEST_TOML_CONTENTS`, with its whole `Manifest.toml` (44 packages, counting the ones PlutoUI uses internally). Whoever opens the file in Pluto will have the same versions, without installing anything by hand: it is the `Pkg.instantiate()` from *Environments and packages*, done automatically.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia: vectors of vectors (of integers, of symbols and of strings), `unique`, `ex isa Symbol` and `ex isa Expr`, `cond && return x`, and `eval(Meta.parse(…))` in a loop. When there is something it can't do, it tells you so and sends you to the cloud: Pluto, PlutoUI and `@bind`, and vectors of vectors of other types, such as `[[1.5], [2.5]]`.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| A classic notebook | Jupyter (IJulia) | Jupyter | Jupyter, or an `.Rmd` in RStudio |
| Each cell runs | when you run it | when you run it | when you run it |
| A reactive notebook | Pluto | marimo | Shiny (an app, not a notebook) |
| One name in two cells | `Multiple definitions for z` | `MultipleDefinitionError` | — |
| Cells in a cycle | `Cyclic references among y and x` | `CycleError` | — |
| The file | `notebook.jl`, a Julia program | `notebook.py`, a Python program | `.Rmd` or `.qmd`, which is rendered |

marimo does the same thing in Python as Pluto does: it reads what each cell defines and uses, and sorts them by the graph. With two cells `z = 3` and `z = 4`, marimo 0.25.2 didn't run the notebook and gave `This app can't be run because it has multiple definitions of the name z`; with two cells in a cycle, `This app can't be run because it has cycles`; and with `z = 10 * y` at the top and `x = 2` at the bottom, it wrote `z = 30`. In Jupyter, each cell runs when you tell it to, and the number beside it, `[3]`, says in what order: the hidden state from section 1. In R, Shiny reacts like Pluto, but to make apps, not notebooks.
:::

## Connections

- Reading a cell without running it is *Metaprogramming*: `Meta.parse`, the head and the arguments of an `Expr`, and `eval`.
- `add_names!`, `affected` and `reaches` are recursive functions, like `fact` in *Functions*, and `add_names!` ends in `!` because it changes the vector it receives.
- `order` and `seen` are each a single vector shared by all the calls, as in *Memory: copies and views*.
- `cond && return true` is the short form of `condition && throw(…)`, from *Errors and testing*.
- A Pluto notebook stores its `Project.toml` and its `Manifest.toml`, the ones from *Environments and packages*.
- `findall` and `count(==(d), …)` use functions as values, as in *Functions* and *Probability and simulation*.

## What is still missing

In the notebook's graph, sometimes two cells don't depend on each other: if `a = f(x)` and `b = g(x)` both use `x`, but neither uses the other, it doesn't matter which one is calculated first. So why not calculate them at the same time? Your computer has several cores, and each one can do a calculation while another does a different one. But splitting up the work has its traps: two cores that write to the same vector, or that add to the same variable, can overwrite each other. That is the last chapter of this part: *Parallelism*.

## Exercises

1. **More hidden state.** In section 1, after changing the first cell to `x = 5` and running it by itself, also run **only the third one**, `z = 10 * y`. What is `(x, y, z)`? Has it fixed anything?

2. **Reading cells.** What do `read_cell("area = base * height / 2")` and `read_cell("n = length(v) + v[1]")` give? Why doesn't `length` appear?

3. **One more cell.** Add a fifth cell to the notebook in section 3, `u = y * w`. Write its `defines` and `uses` and calculate `after`. Which cells come after cell 2 now?

4. **Change the second one.** With the notebook in section 4, already with `x = 5`, change cell 2 to `y = x - 1`. What does `affected(2, after)` give? What is `(x, y, z, w)` afterward?

5. **The order on the page.** Write the cells from section 4 backward: `["w = x + z", "z = 10 * y", "y = x + 1", "x = 2"]`. Calculate `after` (`x` is now cell 4) and `affected(4, after)`. In what order do the cells run?

6. **A cell that changes a vector.** What does `read_cell("push!(v, 4)")` give? What is wrong with what it says the cell defines?

::::{div}
:class: afondo
7. **Your first notebook.** Install Pluto, open it with `Pluto.run()` and write three cells: `x = 2`, `y = x + 1` and `z = 10 * y`. Change the first one to `x = 5`. Which cells are recalculated? Then add a fourth cell, `x = 3`. What happens?

8. **Inside the file.** Save the notebook from exercise 7, with the `z` cell at the very top, and open the `.jl` file with a text editor. In what order are the cells? Where is the order of the page? What happens if you run it with `julia notebook.jl`?
::::

## Answers

1. `(5, 3, 30)`. The third cell has run again, but with the same old `y`, 3, which was calculated with `x = 2`: `z` is still 30. To fix it you have to run cell 2 before cell 3, which is exactly what the graph decides.
2. `(:area, [:base, :height])` and `(:n, [:v])`. In `base * height / 2`, `*` and `/` are functions, and the `2` isn't a name. In `length(v) + v[1]`, `length` is the function of a call and `add_names!` skips it; `v` appears twice in the tree, in `length(v)` and in `v[1]`, but `unique` leaves only one. The `1` in `v[1]` is a number.
3. `defines = [:x, :y, :z, :w, :u]` and `uses = [Symbol[], [:x], [:y], [:x, :z], [:y, :w]]`. `after` is `[[2, 4], [3, 5], [4], [5], Int64[]]`: now cells 3 and 5 come after cell 2, because `u` uses `y`.
4. `[2, 3, 4]`: cell 1 doesn't use `y` and isn't recalculated. Afterward, `(x, y, z, w)` is `(5, 4, 40, 45)`.
5. `defines = [:w, :z, :y, :x]` and `uses = [[:x, :z], [:y], [:x], Symbol[]]`, so `after = [Int64[], [1], [2], [1, 3]]`. `affected(4, after)` is `[4, 3, 2, 1]`: first `x = 2`, then `y`, then `z` and finally `w`. The cells are backward on the page, but they run in the order of the graph, as in Pluto.
6. `(:push!, [:v])`. `read_cell` takes the first argument of the expression as the name being defined, and here the expression isn't an assignment, but the call `push!(v, 4)`: its first argument is the function, `:push!`. The cell doesn't define anything; it **changes** `v` in place. Pluto reads it correctly (it defines nothing, it uses `push!` and `v`), but for that very reason it doesn't recalculate the cells that use `v` when this one changes the vector: it is what Pluto doesn't see, in the “In depth” section. To fix `read_cell`, you would have to check first whether `ex.head == :(=)`.

::::{div}
:class: afondo
7. When you change `x`, Pluto recalculates the three cells: `x`, and then `y` and `z`, which depend on it. With the fourth cell, `x = 3`, Pluto marks the two cells that define `x` with `Multiple definitions for x` and the suggestion to put them together in a `begin … end`; `y` and `z` give `UndefVarError`, because `x` stops existing until you remove one of the two.
8. The cells are in the order of the graph, `x = 2`, `y = x + 1` and `z = 10 * y`, each one after a line `# ╔═╡` with its identifier. The order of the page is at the end, in the list `# ╔═╡ Cell order:`, where the `z` cell comes first. `julia notebook.jl` runs the file as a normal program, from top to bottom, with no errors: that is why Pluto saves the cells in the order of the graph. It doesn't write anything, because a program only writes what it prints.
::::
