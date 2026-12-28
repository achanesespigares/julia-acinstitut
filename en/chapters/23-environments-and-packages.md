---
title: Environments and packages
subtitle: What a package is on the inside, which version of each one is used and how to repeat the same environment on another computer
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

Since *Data tables* you have been writing `using DataFrames`; since *Plots*, `using Plots`. Both are **packages**: code that doesn't come with Julia, that someone wrote and that had to be installed before you could use it. In *Errors and testing*, `using Test` worked without installing anything, because `Test` comes with Julia. And the end of that chapter left several questions: where packages are installed, how Julia knows which version to use and how another person can be sure of having the same ones.

## The question

What is a package, on the inside? What exactly does `using` do? If a package changes over time and is released in versions, how does Julia decide which one to use? And how do you get your program to use the same ones on another computer?

## The idea

A package is, on the inside, a **module**: a box with a name that stores its functions and its variables, and that decides which ones it **exports**, that is, which ones can be used from outside without writing the name of the box in front. `using` opens the box.

Each package is released in numbered **versions**, such as `1.8.3`, and the numbers say what has changed. An **environment** is a folder with two lists. `Project.toml` says which packages you want and which versions you accept. `Manifest.toml` writes down the exact versions that were chosen, including those of the packages they use internally. With the second list, another computer can repeat the same environment.

:::{important} What you can see and what you can't
Installing a package depends on the network and on the computer, and it can't be repeated in the viewer. The viewers show what is the same on any computer: modules, version numbers and the rule used to choose them. Installing, package mode and a package's tests are in the “In depth” section, with what they gave on the test computer.
:::

## Building it

### 1 · A module

:::{tip} Predict
`round_off` isn't in the `export` list. Will you be able to call it from outside the module? And if you write `Grades.round_off`?
:::

```{code-cell} julia
module Grades
export average, passed
const MINIMUM = 5
round_off(x) = round(x; digits = 1)
average(v) = round_off(sum(v) / length(v))
passed(n) = n >= MINIMUM
end
using .Grades
grades = [6.5, 8.0, 4.5]
m = average(grades)
passed(m)
Grades.round_off(7.26)
Grades.MINIMUM
round_off(7.26)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/23-environments-and-packages-1.json","config":{"etiqueta":"module · export · using","idea":"A module is a box with a name for variables and functions. What it exports is used from outside just as it is, after using; the rest, with the name of the module in front: Grades.round_off.","titulo":"A module"}}
```

`module Grades … end` defines a **module**, a namespace of its own. Inside there are four names: the constant `MINIMUM` and the functions `round_off`, `average` and `passed`. The viewer draws the module as a card with its names, and marks the two it exports.

`using .Grades` makes the names that `Grades` exports visible in the main program. The dot in front says that the module is here, in this same program. An installed package is loaded without a dot, as in `using DataFrames`. From that line on, `average(grades)` calls the `average` in `Grades`. Look at the call: inside `average`, `round_off` is written with nothing in front, because inside a module its own names can always be seen.

From outside, you reach what isn't exported with the name of the module in front: `Grades.round_off(7.26)` gives `7.3`, and `Grades.MINIMUM` gives `5`. But `round_off` by itself doesn't exist for the main program, and the last line gives an `UndefVarError`.

Why bother with a box? So that two authors can use the same name without getting in each other's way, and to separate what the package **promises**, which is what it exports, from its internal pieces, which it can change whenever it likes. `DataFrames` exports `DataFrame`, `groupby` and `combine`, and inside it has hundreds of functions that you don't see.

### 2 · Two modules, the same name

:::{tip} Predict
`Grades` and `Stats` both export a function called `average`. What will Julia do with the last line? Will it choose one of the two?
:::

```{code-cell} julia
module Grades
export average
average(v) = round(sum(v) / length(v); digits = 1)
end
module Stats
export average
average(v) = sum(v) / length(v)
end
using .Grades
using .Stats
v = [6.5, 8.0, 4.5]
Grades.average(v)
Stats.average(v)
average(v)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/23-environments-and-packages-2.json","config":{"etiqueta":"Grades.average · Stats.average","idea":"With the name of the module in front there is no possible doubt. If two modules export the same name, Julia doesn't choose for you: the name by itself gives an error asking you to say which one you mean.","titulo":"Two modules, the same name"}}
```

There are two different `average` functions, one in each box. With the name of the module in front there is no doubt: `Grades.average(v)` rounds, `6.3`, and `Stats.average(v)` doesn't, `6.333333333333333`.

The two `using` lines make both `average` functions visible at once, and Julia doesn't complain until the program writes `average` by itself. Then it doesn't choose: for the main program, `average` isn't defined, and the message explains why. Two or more modules export different things with that name, and you have to say which one you mean: with the name of the module in front, or by importing only one of them, `using .Grades: average` (exercise 2).

Other languages choose for you, and take the last one loaded, as you can see in the table at the end of this chapter. Julia prefers a clear error to an average that isn't the one you thought it was.

### 3 · Version numbers

:::{tip} Predict
Which version is newer, 1.10.0 or 1.9.2? And what will Julia say if you compare them as strings?
:::

```{code-cell} julia
v = v"1.8.3"
typeof(v)
v"1.10.0" > v"1.9.2"
"1.10.0" > "1.9.2"
versions = [v"1.10.0", v"1.9.2", v"1.2.0", v"1.10.1"]
sort(versions)
maximum(versions)
VERSION
VERSION >= v"1.10"
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/23-environments-and-packages-3.json","config":{"etiqueta":"v\"1.8.3\" · VersionNumber","idea":"A version number has three parts, major.minor.patch, and Julia compares it part by part, as numbers: v\"1.10.0\" comes after v\"1.9.2\". As strings, it would be the other way around.","titulo":"Version numbers"}}
```

`v"1.8.3"` isn't a string: it is a value of type `VersionNumber`, with three parts, the major (1), the minor (8) and the patch (3). They are compared part by part, as numbers, and that is why `v"1.10.0"` is greater than `v"1.9.2"`: 10 is more than 9. The strings `"1.10.0"` and `"1.9.2"` are compared letter by letter, as when you put words in alphabetical order, and at the third letter `'1'` comes before `'9'`: as strings, the order is the other way around. `sort` and `maximum` use the order of the versions.

Each part has a meaning, the one proposed by **semantic versioning** (*semver*), which almost all Julia packages follow:

- the **patch** goes up with a fix, without changing anything the package promises;
- the **minor** goes up with new things that don't break what was there;
- the **major** goes up when something changes in such a way that a program that used to work may stop working.

Before 1.0, in the `0.x` versions, anything can change: there, the minor plays the part of the major.

`VERSION` is the version of Julia that is running the program: `v"1.13.4"`, the one used in the book, and the one the lab imitates. Packages also say which Julia they need: `DataFrames` 1.8.3 asks for 1.10 or later, and that is why it makes sense to ask `VERSION >= v"1.10"`. You read the three parts with `v.major`, `v.minor` and `v.patch`, which are unsigned 32-bit integers: Julia writes `v.major` as `0x00000001`, in hexadecimal.

### 4 · Which versions a project accepts

:::{tip} Predict
A project says that it wants `CSV` in version `"0.10"`. Will it accept 1.3.0, which is newer?
:::

```{code-cell} julia
function accepts(compat, v)
    if compat.major > 0
        return compat <= v < VersionNumber(compat.major + 1)
    elseif compat.minor > 0
        return compat <= v < VersionNumber(0, compat.minor + 1)
    else
        return compat <= v < VersionNumber(0, 0, compat.patch + 1)
    end
end
accepts(v"1.8", v"1.8.3")
accepts(v"1.8", v"1.7.1")
accepts(v"1.8", v"2.0.0")
accepts(v"0.16", v"0.16.1")
accepts(v"0.16", v"0.17.0")
for v in [v"0.10.17", v"1.0.0", v"1.3.0"]
    println("CSV ", v, ": ", accepts(v"0.10", v) ? "yes" : "no")
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/23-environments-and-packages-4.json","config":{"etiqueta":"[compat] · semver","idea":"A project doesn't give an exact version: it says the lowest one it works with, and accepts the ones that follow until the part that could break it changes. \"1.8\" accepts from 1.8.0 up to 2.0.0, not included.","titulo":"Which versions a project accepts"}}
```

A project's `Project.toml` doesn't write down exact versions: in its `[compat]` section it says, for each package, **the lowest version** it works with, and Pkg, Julia's package manager, accepts all the ones that come after it as long as the part that could break the program doesn't change. `accepts` writes that rule with an `if`:

- `"1.8"` accepts from 1.8.0 up to 2.0.0, not included: 1.8.3 is accepted, 1.7.1 isn't (it is earlier) and neither is 2.0.0 (the major changes);
- `"0.16"` accepts from 0.16.0 up to 0.17.0, not included: before 1.0, it is the minor that can break things;
- and one like `"0.0.3"` only accepts 0.0.3.

The rule is Pkg's: checked with `Pkg.Versions.semver_spec` in Julia 1.13.4 with these same versions.

The loop uses real versions of `CSV`, the package for reading and writing tables from *Data tables*: in Julia's package registry, 0.10.17 was followed by 1.0.0. A project written for 0.10 doesn't move to 1.0 by itself, even though it is newer, because that change might break it. To move, someone has to change the `[compat]` by hand, after checking that everything still works.

### 5 · Choosing the versions: the manifest

:::{tip} Predict
`DataFrames` asks for `Tables` from 1.9 on, and `CSV` asks for it from 1.14 on. Which version of `Tables` will be chosen?
:::

```{code-cell} julia
accepts(compat, v) = compat <= v < VersionNumber(compat.major + 1)
choose(versions, compat) = maximum(filter(v -> accepts(compat, v), versions))
versions = Dict(
    "DataFrames" => [v"1.7.1", v"1.8.0", v"1.8.3"],
    "CSV" => [v"0.10.17", v"1.0.0", v"1.3.0"],
    "Tables" => [v"1.8.1", v"1.12.1", v"1.13.0", v"1.14.0"])
project = Dict("DataFrames" => v"1.8", "CSV" => v"1")
manifest = Dict{String, VersionNumber}()
for (name, compat) in project
    manifest[name] = choose(versions[name], compat)
end
manifest
needs = [v"1.9", v"1.14"]
manifest["Tables"] = maximum(filter(v -> all(c -> accepts(c, v), needs), versions["Tables"]))
manifest
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/23-environments-and-packages-5.json","config":{"etiqueta":"Project.toml → Manifest.toml","idea":"For each package, the version chosen is the newest one accepted by everyone who asks for it, including the packages that use it internally. The list of what was chosen, with exact versions, is the manifest.","titulo":"Choosing the versions: the manifest"}}
```

This program does, on a small scale, what Pkg does when you install packages. `accepts` is the rule from section 4 for versions from 1.0 on, which covers all the ones the project asks for here. `choose` keeps the **newest** version that the project accepts: `filter` leaves the valid ones and `maximum` takes the greatest.

`project` is what a `Project.toml` would say: `DataFrames` from 1.8 on and `CSV` from 1 on. For each one, the loop writes down the chosen version in `manifest`: 1.8.3 and 1.3.0.

But those packages use others internally, and each version says which versions of those it accepts. The two here use `Tables`: in the registry, `DataFrames` 1.8.3 asks for `Tables` from 1.9 on, and `CSV` 1.3.0 asks for it from 1.14 on. The version of `Tables` has to work for both at once: `all(c -> accepts(c, v), needs)` checks it with each candidate, and stops looking as soon as one requirement says no: with 1.8.1, the first one is enough. 1.14.0 wins. If none worked for all of them there would be no solution, and Pkg would say so (it is in the “In depth” section).

The final dictionary is a **manifest**: the list of each package with its exact version. It is what `Manifest.toml` stores. `Project.toml` says what you want, and another day, with new versions in the registry, it could lead to a different choice; `Manifest.toml` says what was chosen. With it, another computer installs exactly the same thing.

The versions in the program are real: they are the ones in the General registry of packages on November 21, 2026, including the newest of each one. Pkg does the same thing with all the dependencies at once (`DataFrames` 1.8.3 alone uses 22 packages), with a smarter search, which also tries older versions when the newest one doesn't fit.

::::{div}
:class: afondo
### 6 · Environments and packages, in depth

**Package mode.** In the REPL, the `]` key switches to package mode, with the prompt `(@v1.13) pkg>`. `add DataFrames` installs a package, `status` lists the ones in the environment, `update` brings them up to date within what `[compat]` accepts, and `rm DataFrames` removes it. The Backspace key goes back to normal mode. The same thing, in a program, is `using Pkg; Pkg.add("DataFrames")`, `Pkg.status()`…

**One environment per project.** If you don't do anything, Julia uses your user's general environment, `@v1.13`, whose `Project.toml` is in `~/.julia/environments/v1.13/` (`Base.active_project()` tells you). For a project, the normal thing is an environment of its own, in its folder: `julia --project=.` or, inside Julia, `Pkg.activate(".")`. The prompt changes to the name of the project, and the first `add` creates `Project.toml` and `Manifest.toml` there. The book has its own, in the folder `herramientas`, with its four packages:

```toml
[deps]
DataFrames = "a93c6f00-e57d-5684-b7b6-d8193f3e46c0"
JSON = "682c06a0-de6a-54ab-a142-c8b1cf79cde6"
Plots = "91a5bcdd-55d7-5caf-9e0b-520d859cae80"
Statistics = "10745b16-79ce-11e8-11f9-7d13ad32a3b2"
```

Each package comes with its **UUID**, a unique identifier: two packages can have the same name, but not the same UUID. Its `Manifest.toml` starts by saying which Julia it was made with (`julia_version = "1.13.4"`) and has one entry per package, for the four of them and for all the ones they use internally, each with its exact version (`version = "1.8.3"` in the one for `DataFrames`).

**Repeating an environment.** So that another person has the same thing, you give them the folder with the two files and, in it, they run `Pkg.instantiate()`: it installs exactly the versions in the manifest. It is what the original Spanish edition of this book does on GitHub every time something changes, before it checks the lab's interpreter.

**Where they live.** Packages are stored in the **depot**, `DEPOT_PATH[1]`, which is usually `~/.julia`: the code in `~/.julia/packages/DataFrames/…`, with one folder per version, so two projects can use different versions of the same package without getting in each other's way; the compiled version, in `~/.julia/compiled/v1.13`; and the registry, in `~/.julia/registries`. The General registry, the list of packages that Pkg knows about, had 14,811 on the test computer on November 21, 2026.

**When no version fits.** If the requirements clash, Pkg doesn't install anything and explains why. Asking for `DataFrames` 1.8.3 and `Tables` 1.8.1 at the same time gives `Unsatisfiable requirements detected for package Tables`, and a list that ends in `restricted by compatibility requirements with DataFrames [a93c6f00] to versions: 1.9.0 - 1.14.0 — no versions left`: `DataFrames` wants a `Tables` from 1.9 on, and 1.8.1 was asked for.

**A package of your own and its tests.** `Pkg.generate("Grades")` creates the folder of a package: `Grades/Project.toml`, with its name, a new UUID and `version = "0.1.0"`, and `Grades/src/Grades.jl`, with a `module Grades … end` inside. The tests go in `test/runtests.jl`, with the `@test` and `@testset` from *Errors and testing*, and you run them with `Pkg.test()` (or `test` in package mode), which runs them in a separate, clean environment. That environment only has the packages the project declares: if you don't declare `Test` (in `[extras]` and `[targets]` in `Project.toml`, or in a `test/Project.toml`), the tests fail with `Package Test not found in current path`. With `Test` declared, the test computer printed `Test Summary: | Pass  Total  Time`, `average | 2  2  0.1s` and `Testing Grades tests passed`.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia: modules (`module`, `export`, `const`, `using .Grades`, `using .Grades: average`, `import .Grades: average` and `Grades.average`) and version numbers (`v"…"`, `VersionNumber(…)`, `VERSION`, their parts and their comparisons). When there is something it can't do, it tells you so and sends you to the cloud: installing packages, `Pkg` and package mode, a module inside another one or inside a block, loading packages other than the ones in the book, and versions with an extra part such as `v"1.9.0-rc1"`.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| A namespace | `module Grades … end` | each file, `grades.py`, is a module | each package has its own |
| Use what it exports | `using .Grades` | `from grades import *` | `library(dplyr)` |
| With its name in front | `Grades.average` | `grades.average` | `dplyr::filter` |
| Two with the same name | an error when you use it | the last one imported wins | the last one loaded wins, with a message |
| Compare versions | `v"1.10.0" > v"1.9.2"` | `Version("1.10.0") > Version("1.9.2")` | `package_version("1.10.0") > package_version("1.9.2")` |
| Install | `Pkg.add("DataFrames")` | `pip install pandas` | `install.packages("dplyr")` |
| One environment per project | `Project.toml` and `Manifest.toml` | `venv`, and `requirements.txt` or `uv.lock` | `renv` and `renv.lock` |

In Python, `from grades import average` followed by `from stats import average` leaves the second one without telling you. In R, `library(dplyr)` tells you what it is masking (“The following objects are masked from 'package:stats': filter, lag”) and goes on. In all three, `"1.10.0" > "1.9.2"` as strings is false. Checked with Python 3.13 and packaging 26.3, and with R 4.3.3 and dplyr.
:::

## Connections

- `using DataFrames`, from *Data tables*, `using Plots`, from *Plots*, and `using Test`, from *Errors and testing*, open modules like `Grades`.
- The name of the module in front had already turned up: `Random.seed!`, in *Probability and simulation*, and `Base.:+`, in *Multiple dispatch*, where `+` is a function of the `Base` module.
- In *Metaprogramming*, `@macroexpand` wrote `Main.println`: `Main` is the module of the main program, and `Grades` lives inside it (`Main.Grades`).
- Strings are compared letter by letter, which is how `sort` put the names in alphabetical order in *Tuples and dictionaries*; version numbers are compared part by part.
- `filter`, `maximum` and `all(c -> …, needs)` use functions as values, as in *Functions*, and the manifest is a dictionary from *Tuples and dictionaries*.

## What is still missing

Every program in the book runs from top to bottom, and if you change a line near the beginning, you have to run it all again to see what changes. What if the program knew what depends on what, and when you changed a line only the things that use it were calculated again? Pluto, a notebook for Julia, does that. It also stores its own `Project.toml` and its `Manifest.toml` inside the notebook file: whoever opens it will have the same versions. That is the next chapter: *Reactive notebooks with Pluto*.

## Exercises

1. **What isn't exported.** With the module `Grades` from section 1 and `using .Grades`, what does `Grades.MINIMUM + 1` give? And `MINIMUM` by itself? Why?

2. **Fix section 2.** Change the `using .Grades` in section 2 so that the last line works and gives the rounded average, without touching the modules.

3. **Sort by hand.** Sort `v"0.10.0"`, `v"0.9.12"`, `v"1.0.0"` and `v"0.10.2"` from lowest to highest, and check it with `sort`.

4. **Predict.** With the function `accepts` from section 4, what do `accepts(v"1.2", v"1.10.0")` and `accepts(v"0.2", v"0.10.0")` give?

5. **A module of your own.** Write a module `Conversion` that stores inside it the constant `ABSOLUTE_ZERO = -273.15` and exports a function `to_fahrenheit(c)`, which gives `9c / 5 + 32` and throws a `DomainError` if `c` is below absolute zero. What do `to_fahrenheit(100)` and `to_fahrenheit(-40)` give?

6. **An old project.** In section 5, change the project so that it asks for `CSV` from `"0.10"` on, with the function `accepts` from section 4. Which version of `CSV` is chosen? That version asks for `Tables` from 1.1 on: which one is chosen now?

::::{div}
:class: afondo
7. **Your first environment.** On your computer, create an empty folder, open Julia in it with `julia --project=.` and, in package mode, type `add Statistics`. Which files appear in the folder? Which version of `Statistics` does `Manifest.toml` write down?

8. **A package with tests.** Create a package with `Pkg.generate("Grades")`, change `src/Grades.jl` so that it exports an `average`, write a `test/runtests.jl` with two `@test` lines and run `Pkg.test()` from the package's folder. What happens if you don't declare `Test` in `Project.toml`?
::::

## Answers

1. `Grades.MINIMUM + 1` gives `6`: with the name of the module in front, you can reach any name inside it, whether it is exported or not. `MINIMUM` by itself gives ``UndefVarError: `MINIMUM` not defined in `Main` ``: `Grades` doesn't export it, so `using .Grades` doesn't make it visible.
2. `using .Grades: average` instead of `using .Grades`. That way you bring in only `average` from `Grades`, by name, and a name imported like that wins over the ones that are only exported: `average(v)` gives `6.3`. Writing `Grades.average(v)` on the last line works too.
3. `v"0.9.12"`, `v"0.10.0"`, `v"0.10.2"` and `v"1.0.0"`. Part by part: all the ones that start with 0 come before the 1, and among them, minor 9 comes before 10, even though `"0.9.12"` as a string would go after. `sort` gives `VersionNumber[v"0.9.12", v"0.10.0", v"0.10.2", v"1.0.0"]`.
4. `true` and `false`. `"1.2"` accepts everything from 1.2.0 up to 2.0.0, not included, and 1.10.0 is in there: 10 is more than 2. `"0.2"` only accepts from 0.2.0 up to 0.3.0, and 0.10.0 is outside: before 1.0, each minor can break things.
5. One way:

   ```julia
   module Conversion
   export to_fahrenheit
   const ABSOLUTE_ZERO = -273.15
   function to_fahrenheit(c)
       c < ABSOLUTE_ZERO && throw(DomainError(c, "below absolute zero"))
       return 9c / 5 + 32
   end
   end
   using .Conversion
   ```

   `to_fahrenheit(100)` gives `212.0` and `to_fahrenheit(-40)` gives `-40.0`: it is the temperature that is written the same on both scales.
6. `CSV` 0.10.17, the newest of the 0.10 series, and not 1.3.0. With `needs = [v"1.9", v"1.1"]`, `Tables` is still 1.14.0: it is the newest one that both accept, because both requirements go from some 1.x up to 2.0.0, not included.

::::{div}
:class: afondo
7. `Project.toml` and `Manifest.toml` appear. The first one has a line in `[deps]`, `Statistics` with its UUID. The second has an entry `[[deps.Statistics]]` with the exact version that was installed (1.11.5 on the test computer, with Julia 1.13.4) and those of the packages it uses internally.
8. With `Test` declared, Julia prints the summary of the tests (`Test Summary: | Pass  Total`) and `Testing Grades tests passed`. Without declaring it, the tests never get to run: `Pkg.test()` runs them in a separate environment that only has the packages the project declares, and it fails with `Package Test not found in current path` and `Package Grades errored during testing`.
::::
