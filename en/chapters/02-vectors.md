---
title: Vectors and ranges
subtitle: Many values under one name, and the dot that works with them all
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You have the grades from an exam: 9, 6.5, 4 and 7.5. (They run from zero to ten, as in Spain, and five is a passing grade.) You want to know the average, how many students passed and what each grade would be if you gave everybody an extra half point. With what you learned in the previous chapter you would need four variables, `grade1`, `grade2`, `grade3` and `grade4`, and four additions. With thirty students, thirty.

## The question

How do you store many values under one name? And how do you do the same operation with all of them at once, without repeating it by hand?

## The idea

A **vector** is a row of boxes numbered from 1, all of the same type. You write it in square brackets: `grades = [9.0, 6.5, 4.0, 7.5]`. `grades[1]` is the first box and `grades[end]` is the last one.

To work with all the boxes at once, Julia uses **the dot**. `grades .+ 0.5` adds half a point to each grade, and `sqrt.(grades)` calculates the square root of each one. A dot before an operator, or after the name of a function, reads “to each element”.

:::{important} The dot says “to each one”
In Julia, `grades + 0.5` gives an error: adding a number to a vector is not defined in mathematics. `grades .+ 0.5` does work, because it asks for 0.5 to be added **to each** grade. The dot makes explicit what R does without telling you.
:::

## Building it

### 1 · Creating a vector and looking inside

:::{tip} Predict
`[1, 2.5, 3]` mixes whole numbers and a decimal, and a vector accepts only one type. Which type will it be?
:::

```{code-cell} julia
grades = [9.0, 6.5, 4.0, 7.5]
length(grades)
grades[1]
grades[end]
mixed = [1, 2.5, 3]
grades[2] = 6.8
grades[5]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/02-vectors-1.json","config":{"etiqueta":"vector · indices","foco":"grades","idea":"Each box has its number, starting from 1. end is the last one. When you mix integers and decimals, Julia converts them all to decimals. And it won't let you read a box that doesn't exist.","titulo":"One name, many boxes"}}
```

The boxes are numbered **from 1**, as in R and as in mathematics: the first element of a vector $v$ is $v_1$. Inside the square brackets, `end` means “the last one”, so `grades[end]` works whatever the length is.

`mixed` turns out to be a `Vector{Float64}`: the integers 1 and 3 have become `1.0` and `3.0`. Julia looks for a type that all the values can be converted to, and uses it for the whole vector. If there isn't one, as in `[1, "two"]`, the vector is a `Vector{Any}`, which can hold anything. It works, but it is much slower.

You can change the boxes: `grades[2] = 6.8` changes the second one. What you can't do is read a box that doesn't exist. `grades[5]` gives a `BoundsError`, an “out of bounds” error. Julia doesn't make up a value for the fifth box: it stops.

### 2 · The dot: working with all of them

:::{tip} Predict
`grades .+ 0.5` adds half a point to each grade. What do you think `grades .>= 5` will give?
:::

```{code-cell} julia
grades = [9.0, 6.5, 4.0, 7.5]
raised = grades .+ 0.5
doubled = 2 .* grades
passed = grades .>= 5
sum(passed)
average = sum(grades) / length(grades)
grades + 0.5
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/02-vectors-2.json","config":{"etiqueta":"broadcasting · .+ .>=","foco":"grades","idea":"With the dot, the operation is done box by box and you get another vector. A comparison with a dot gives a vector of true and false. Without the dot, adding a number to a vector is an error.","titulo":"The dot: to each one"}}
```

Each operation with a dot returns **a new vector** of the same size. `raised` and `doubled` are vectors of decimals. `passed` is a vector of `true` and `false`, one answer per grade.

Its type is `BitVector`, a version of `Vector{Bool}` that stores each answer in a single bit. In the console, Julia writes its elements as `1` and `0`. And since `true` counts as 1 when you add, `sum(passed)` tells you how many passed: 3.

`sum`, `length`, `maximum` and `minimum` work with the whole vector and take no dot: they return a single number.

At the end, `grades + 0.5` gives an error. It is worth reading: *no method matching +(::Vector{Float64}, ::Float64)*. Julia doesn't know how to add a vector and a number, and on the next line it suggests using `.+`.

The dot works with any operator (`.-`, `.*`, `./`, `.^`, `.==`…) and with any function, your own included: `sqrt.(v)`, `round.(v)`, `abs.(v)`. And you can chain them: `2 .* v .+ 1` does both calculations box by box in a single pass.

:::{note} And with two vectors?
Between two vectors of the **same size**, `+` and `-` do work without a dot, because adding vectors does exist in mathematics: `[1, 2] + [3, 4]` gives `[4, 6]`. With different sizes, Julia gives an error (`DimensionMismatch`), with or without the dot. The only exception is a vector with a single box: with the dot, Julia repeats it. R, on the other hand, would repeat the short vector without asking.
:::

### 3 · Ranges

The vector you need is often a sequence with a fixed step: from 1 to 10, from 0 to 1 in steps of 0.25… That is what **ranges** are for. You write them as `start:stop` or `start:step:stop`.

```{code-cell} julia
r = 1:5
evens = 2:2:10
quarters = 0:0.25:1
v = collect(r)
sum(1:100)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/02-vectors-3.json","config":{"etiqueta":"ranges · start:step:stop","idea":"1:5 behaves like the vector [1, 2, 3, 4, 5], but it only stores where it starts, where it stops and the step. collect() turns it into a real vector.","titulo":"A range doesn't store its boxes"}}
```

You use a range like a vector: it has a length, you can index it (`r[2]` gives 2) and you can add it up. But it **doesn't store its boxes**: it only remembers where it starts, where it stops and how big the step is, and it calculates each element when you ask for it. That is why `1:1000000` takes up the same space as `1:5`. In the viewer, the boxes of a range have a dotted border.

`collect()` turns a range into a vector with all its boxes. You need it when you want to change one of them. And `sum(1:100)` gives `5050`, the sum that, as the story goes, Gauss worked out as a child without adding term by term.

If you know how many points you want, but not the step, use `range()`: `range(0, 1, length = 5)` gives `0.0:0.25:1.0`. To make the range go backward, the step is negative: `10:-3:1` gives 10, 7, 4, 1.

### 4 · Growing a vector

A vector can start empty and grow. `push!` adds one element at the end and `append!` adds several. When you create an empty vector, you have to say what type its boxes will be: `Float64[]` is a vector of decimals with no elements.

```{code-cell} julia
grades = Float64[]
push!(grades, 8.0)
push!(grades, 5.5)
append!(grades, [7.0, 9.5])
push!(grades, "ten")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/02-vectors-4.json","config":{"etiqueta":"push! · append!","foco":"grades","idea":"Each push! adds a box at the end of the same vector. The type of the boxes doesn't change: a Vector{Float64} has no room for a string.","titulo":"push!: the vector grows"}}
```

Look at the exclamation mark. In Julia, a function whose name ends in `!` **modifies** what it receives: `push!(grades, 8.0)` doesn't create a new vector, it changes `grades`. It is a convention, not a rule of the language, but everybody follows it, and so you can tell at a glance which functions touch your data. `sort(v)` returns a sorted copy; `sort!(v)` sorts `v` itself.

The last `push!` fails because the vector is of type `Float64`, and a string can't be converted into a decimal. The type of the boxes is decided when the vector is created, and it doesn't change.

### 5 · Two names, one vector

:::{tip} Predict
`b = a` and then `b[1] = 100`. Does `a` change too?
:::

```{code-cell} julia
a = [1, 2, 3]
b = a
b[1] = 100
a
c = copy(a)
c[1] = 0
a
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/02-vectors-5.json","config":{"etiqueta":"alias · copy","idea":"b = a gives the same vector a second name: whatever you change through b shows up in a. copy(a) creates a new, independent vector.","titulo":"b = a doesn't copy"}}
```

Yes: `a` is `[100, 2, 3]` too. `b = a` **doesn't copy** the vector: it gives it a second name. `a` and `b` are two labels stuck on the same vector, and the viewer marks them with “↔ the same vector as”. That is why changing a box through `b` changes what you see through `a`.

If you want an independent vector, ask for it: `c = copy(a)` creates a copy, and changing `c` no longer touches `a`.

Nothing like this happens with numbers. If `x = 5`, `y = x` and `y = 7`, `x` is still 5, because `y = 7` doesn't change the 5: it sticks the label `y` on another value. The difference is in `b[1] = 100`, which doesn't move a label but **changes a box** of the vector that both names share. In R this never happens, because R copies the vector as soon as you modify it.

::::{div}
:class: afondo
### 6 · Why a vector has only one type

A `Vector{Float64}` stores its numbers **one after another** in memory, 8 bytes each, with nothing in between. `sizeof([1.0, 2.0, 3.0])` gives `24`: three numbers of 8 bytes. To read box `i`, the computer doesn't have to search: it knows it is 8 × (i − 1) bytes after the first one. And since all the boxes have the same type, Julia compiles the code that adds them only once, specifically for `Float64`, and applies it to them all. That is a good part of its speed.

A `Vector{Any}` is another story. Each box stores the address of a value that lives somewhere else in memory, and Julia has to look at the type of each value before working with it. It works, but it is much slower.

`BitVector` takes the same idea to the extreme: it stores 64 `true`/`false` answers in a single 64-bit number. `Base.summarysize(trues(64))` gives 72 bytes; the same content in a `Vector{Bool}`, `Base.summarysize(fill(true, 64))`, takes up 104.

And the dot? Behind `2 .* v .+ 1` there is no intermediate vector. Julia **fuses** all the dotted operations of an expression into a single pass: for each box, it calculates `2 * v[i] + 1` and writes it in the result. This is called *broadcasting*, and it is one of the most elegant ideas in the language. In the performance chapter you will see how much of a difference it makes.
::::

:::{admonition} The same idea in three languages
:class: seealso
Adding half a point to all the grades and copying a vector:

| | Julia | Python (NumPy) | R |
|---|---|---|---|
| Create | `v = [9.0, 6.5, 4.0]` | `v = np.array([9.0, 6.5, 4.0])` | `v <- c(9, 6.5, 4)` |
| To each one | `v .+ 0.5` | `v + 0.5` | `v + 0.5` |
| First element | `v[1]` | `v[0]` | `v[1]` |
| Last element | `v[end]` | `v[-1]` | `v[length(v)]` |
| Does `b = v` copy? | no: `copy(v)` | no: `v.copy()` | yes, when modified |

Julia and NumPy share vectors between names; R copies them. Julia and R count from 1; Python counts from 0. And only Julia asks for the dot to work box by box.
:::

## Connections

- The dot is the first sign of an idea that runs all through Julia: the same operation adapts to the type of what it receives. In Part IV, with multiple dispatch, you will see how it works internally.
- Vectors of `true` and `false` will be the basis of the **filters** in the next chapter: `grades[grades .>= 5]` keeps only the passing grades.
- The fact that `b = a` shares the vector, and that functions with `!` modify what they receive, will come back in the chapter on functions and in the one on memory.

## What is still missing

You can now get box 2 and find out which grades pass. But how do you get a slice of the vector, or only the passing grades, or the boxes that meet two conditions at once? You will see that in [Indexing, filters and the dot](03-indexing-and-filters.md).

## Exercises

1. **Looking inside.** With `v = [3, 8, 1, 9, 4]`, what do `v[2]`, `v[end]`, `v[end - 1]` and `length(v)` give?

2. **The type of the vector.** Predict the type of `[1, 2, 3]`, `[1, 2.0, 3]`, `[true, false]` and `["a", "b"]`, and check it with `typeof()`.

3. **With and without the dot.** With `v = [1, 2, 3]`, which of these expressions work, and what do they give? `v .* 2`, `v * 2`, `v .+ 1`, `v + 1`, `v .^ 2`, `v ^ 2`.

4. **Counting the passes.** With `grades = [4.5, 7.0, 5.0, 3.2, 8.8]`, use a single expression to calculate how many grades are 5 or more.

5. **Ranges.** Write a range for each sequence and check its length: the multiples of 5 between 5 and 50; from 1 to 0 in steps of 0.1; the odd numbers between 1 and 99.

6. **Who changed?** What are `x` and `y` at the end?

   ```julia
   x = [1, 2, 3]
   y = x
   push!(y, 4)
   x
   ```

::::{div}
:class: afondo
7. **How much space a range takes up.** Compare `sizeof(1:1000)` with `sizeof(collect(1:1000))`. Why is there such a difference?

8. **Gauss's sum.** Use a range to check that the sum of the first $n$ natural numbers is $n(n+1)/2$ for $n = 100$ and $n = 1000$. Why is it better to write `n * (n + 1) ÷ 2` than `n * (n + 1) / 2`?
::::

## Answers

1. `8`, `4`, `9` and `5`. `end - 1` is the second to last box.
2. `Vector{Int64}`, `Vector{Float64}` (the 2.0 forces everything to become a decimal), `Vector{Bool}` and `Vector{String}`.
3. `v .* 2` gives `[2, 4, 6]`, and so does `v * 2`: multiplying a vector by a number exists in mathematics. `v .+ 1` gives `[2, 3, 4]`, but `v + 1` gives an error, because adding a number to a vector is not defined. `v .^ 2` gives `[1, 4, 9]`, and `v ^ 2` gives an error: squaring a vector makes no sense as a mathematical operation.
4. `sum(grades .>= 5)`, which gives `3`.
5. `5:5:50` (10 elements), `1:-0.1:0` (11 elements) and `1:2:99` (50 elements).
6. Both are `[1, 2, 3, 4]`. `y = x` doesn't copy: `x` and `y` are the same vector, and `push!` modifies it.

::::{div}
:class: afondo
7. `sizeof(1:1000)` gives `16`: the range only stores the start and the stop, two integers of 8 bytes. `sizeof(collect(1:1000))` gives `8000`: a thousand integers of 8 bytes. The range calculates each element when you ask for it.
8. `sum(1:100) == 100 * 101 ÷ 2` gives `true` (5050), and so does `sum(1:1000) == 1000 * 1001 ÷ 2` (500500). With `÷` the result is an integer, like the sum; with `/` you get a decimal, `5050.0`. The comparison with `==` would give `true` anyway, but the result wouldn't have the same type as the sum.
::::
