---
title: Indexing, filters and the dot
subtitle: Slices, masks of true and false, and conditions box by box
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In a spreadsheet, to keep only the students who passed, you don't delete rows by hand: you put a **filter** on the grades column, choose “greater than or equal to 5”, and the spreadsheet hides the rest. And if you only want the first three rows, you select them by dragging the mouse.

## The question

How do you get a slice of a vector, or only the boxes that meet a condition, without going through it by hand? And how do you combine two conditions?

## The idea

A number isn't the only thing you can put inside the square brackets. You can put three things there:

- **a number**, `grades[2]`: box 2;
- **a range or a vector of numbers**, `grades[2:4]` or `grades[[1, 3]]`: those boxes, in that order;
- **a vector of `true` and `false`** of the same size, a *mask*: the boxes where there is a `true`.

Since `grades .>= 5` is precisely a mask, `grades[grades .>= 5]` reads “the grades that are greater than or equal to 5”.

:::{important} With vectors, `.&` and parentheses
To combine two conditions box by box, you use `.&` (“and”) or `.|` (“or”), and each condition goes **in parentheses**: `(grades .>= 5) .& (grades .< 9)`. Without the parentheses, Julia groups the `.&` before the comparisons, and the expression no longer means what it seems to.
:::

## Building it

### 1 · Slices of a vector

:::{tip} Predict
`a = grades[2:4]` and then `a[1] = 0.0`. Does `grades` change too?
:::

```{code-cell} julia
grades = [9.0, 6.5, 4.0, 7.5, 3.0, 8.0]
a = grades[2:4]
b = grades[end-1:end]
c = grades[1:2:end]
d = grades[[3, 1, 3]]
a[1] = 0.0
grades
grades[7:8]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/03-indexing-and-filters-1.json","config":{"etiqueta":"indices · slices","idea":"A range inside the square brackets takes those boxes, in order, and makes a new vector with them. Changing the slice doesn't change the original. And asking for boxes that don't exist is an error.","titulo":"A slice is a new vector"}}
```

`grades[2:4]` is boxes 2, 3 and 4. With `end` you count from the end: `grades[end-1:end]` is the last two. With a step, `grades[1:2:end]`, you get the odd-numbered boxes. And with a vector of numbers you get the ones you ask for, in whatever order you like, even repeated: `grades[[3, 1, 3]]` gives `[4.0, 9.0, 4.0]`. Look at the double square brackets. The outer ones belong to the index and the inner ones make the vector `[3, 1, 3]`.

Each slice is a **new vector**: Julia copies the chosen boxes. That is why `a[1] = 0.0` changes `a`, and `grades` stays as it was. The viewer doesn't mark `a` as “the same vector as” `grades`. It is exactly the opposite of what happened with `b = a` in the previous chapter.

The last line asks for boxes 7 and 8 of a vector that has 6, and Julia stops with a `BoundsError`. An empty range, on the other hand, is not an error: `grades[4:3]` gives `Float64[]`, a vector with no boxes.

### 2 · Filtering with a mask

:::{tip} Predict
`passed = grades .>= 5` is a vector of `true` and `false`. What do you think `grades[passed]` gives?
:::

```{code-cell} julia
grades = [9.0, 6.5, 4.0, 7.5, 3.0, 8.0]
passed = grades .>= 5
good = grades[passed]
average = sum(good) / length(good)
count(passed)
findall(passed)
failing = grades[.!passed]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/03-indexing-and-filters-2.json","config":{"etiqueta":"filters · masks","idea":"passed has a true or a false for each grade. Used as an index, it lets through the boxes with true. .! flips each box: the failing grades.","titulo":"The mask chooses"}}
```

`passed` and `grades` have the same size, 6, and line up box by box: the first `true` in `passed` says that the first grade gets through the filter. `grades[passed]` collects the grades with `true`, in their order: `[9.0, 6.5, 7.5, 8.0]`. With that, the average of the passing grades is a single line, 7.75.

Two functions work directly with the mask:

- `count(passed)` counts the `true` values: 4.
- `findall(passed)` says **where** they are: `[1, 2, 4, 6]`. It is the vector of positions that corresponds to the mask: `grades[[1, 2, 4, 6]]` gives the same as `grades[passed]`.

To flip a mask, you use `.!`, “not” box by box: `.!passed` has `true` where there was `false`. That is why `grades[.!passed]` gives the failing grades.

You don't usually need to store the mask under a name: `grades[grades .>= 5]` filters in a single line. If no grade gets through the filter, the result is an empty vector, not an error.

### 3 · Two conditions at once

:::{tip} Predict
The last line is like the second, but without parentheses. Will it give the same result?
:::

```{code-cell} julia
grades = [9.0, 6.5, 4.0, 7.5, 3.0, 8.0]
between = (grades .>= 5) .& (grades .< 9)
extremes = (grades .< 5) .| (grades .>= 9)
grades[between]
two = grades[grades .> 2 .&& grades .< 7]
grades .>= 5 .& grades .< 9
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/03-indexing-and-filters-3.json","config":{"etiqueta":".& · .| · .&&","idea":".& and .| combine two masks box by box. Without parentheses, Julia does the .& first (5 .& grades) and the expression fails: “and” can't be applied to an integer and a decimal.","titulo":"And, or, box by box"}}
```

`(grades .>= 5) .& (grades .< 9)` gives `true` in the boxes where both conditions are met: a passing grade, but not an excellent one. `(grades .< 5) .| (grades .>= 9)` gives `true` where at least one of them is met: the extremes.

The last line has no parentheses, and Julia reads it in another way. The `.&` comes before the comparisons, just as multiplication comes before addition. So Julia first calculates `5 .& grades`, “5 and each grade”, and that makes no sense: there is no “and” between an integer and a decimal. The error says so, `no method matching &(::Int64, ::Float64)`. The practical rule is **always use the parentheses**.

Line 5 shows the alternative: `.&&` and `.||` come after the comparisons, like `&&` and `||`, so they don't need parentheses. `grades .> 2 .&& grades .< 7` works just as it is.

:::{note} `&&` or `.&`
`&&` and `||` (without a dot) are for **a single** `true` or `false` value, as in `x > 2 && x < 9`. With vectors they give an error, because a vector is neither true nor false. For vectors, use `.&`, `.|` or `.&&` and `.||`.
:::

### 4 · Changing the chosen boxes

An index also works on the left of the equals sign, to change boxes. Here the dot makes the difference again.

```{code-cell} julia
v = [9.0, 6.5, 4.0, 7.5]
v[v .< 5] .= 5.0
w = [1, 2, 3, 4]
w[2:3] = [20, 30]
w[[1, 4]] .= 0
w[2:3] = 0
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/03-indexing-and-filters-4.json","config":{"etiqueta":"indices · .=","foco":"w","idea":"With .= you put the same value in all the chosen boxes. With = you need a vector of the same size as the slice. And = with a single number is an error that Julia explains.","titulo":"Assigning to a slice"}}
```

`v[v .< 5] .= 5.0` raises the failing grades to 5. It reads “in each box the mask chooses, put 5.0”. This time you don't get a new vector: the boxes change inside `v`.

With `=` you need as many values as boxes: `w[2:3] = [20, 30]` puts 20 in box 2 and 30 in box 3. To put the same number in several boxes you need the dot, `w[[1, 4]] .= 0`.

The last line tries `w[2:3] = 0` without the dot, and Julia explains it in the error itself: *perhaps use broadcasting `.=` instead?*. In other words, “did you mean to use `.=`?”.

::::{div}
:class: afondo
### 5 · Copies and views

The fact that `grades[2:4]` is a copy is a choice Julia makes, not a necessity. Copying has its advantages: the slice is independent and you can change it without fear. It also has a cost: memory and time, which you notice with vectors of millions of boxes.

To avoid copying, Julia has **views**. `@view grades[2:4]` creates no new boxes: it is a window onto boxes 2, 3 and 4 of the original vector. Changing the view changes the original:

```julia
w = @view grades[2:4]      # a SubArray, not a Vector
w[1] = 100.0               # grades[2] is now 100.0
```

Its type tells the story: `SubArray{Float64, 1, Vector{Float64}, Tuple{UnitRange{Int64}}, true}`, “a slice of a `Vector{Float64}` chosen with a range”.

And what about `v[v .< 5] .= 5.0`? There Julia doesn't make a copy that it would then throw away: on the left of a `.=`, a slice is automatically a view. That is why the assignment changes `v`.

One more thing about masks. Julia doesn't grow the result one `true` at a time: `grades[passed]` first calculates how many boxes get through (`count`), to set aside all the space for the result in one go, and then copies them. You will come back to views, with figures for time and memory, in the chapter *Memory: copies and views*. The lab draws views too, so you can try this example there.
::::

:::{admonition} The same idea in three languages
:class: seealso
Keeping the grades between 5 and 9, and a slice:

| | Julia | Python (NumPy) | R |
|---|---|---|---|
| Filter | `v[v .>= 5]` | `v[v >= 5]` | `v[v >= 5]` |
| Two conditions | `v[(v .>= 5) .& (v .< 9)]` | `v[(v >= 5) & (v < 9)]` | `v[v >= 5 & v < 9]` |
| Negate | `v[.!m]` | `v[~m]` | `v[!m]` |
| Boxes 2 to 4 | `v[2:4]` | `v[1:4]` | `v[2:4]` |
| Positions of the `true` values | `findall(m)` | `np.flatnonzero(m)` | `which(m)` |

NumPy needs the parentheses for the same reason as Julia: its `&` also comes before the comparisons. In R you don't need them. And Python's slice counts from 0 and doesn't include the end: `v[1:4]` is boxes 1, 2 and 3, that is, the second, the third and the fourth.
:::

## Connections

- Masks are the way to work with data. In Part III, filtering a table of data will be exactly this: a condition that gives `true` or `false` for each row.
- `findall` and `count` also accept a function instead of a mask, and `filter` always takes one. You will see this properly in the chapter on functions: `filter(x -> x >= 5, grades)` does the same as `grades[grades .>= 5]`.
- The fact that a slice is a copy, and that on the left of `.=` it is a view, will come back in *Memory: copies and views*, in Part IV.

## What is still missing

A filter applies the same rule to all the boxes. But sometimes what you have to do with each grade depends on the grade: writing “excellent”, “good” or “fail”, or stopping as soon as a failing grade turns up. For that you need a program that **decides** and **repeats**: the next chapter, [Deciding and repeating](04-deciding-and-repeating.md).

## Exercises

1. **Slices.** With `v = [10, 20, 30, 40, 50, 60]`, write the index that gives: the first three boxes; the last two; the even-numbered boxes; the vector in reverse order (hint: a range with a negative step).

2. **Counting and locating.** With `t = [12.5, 18.0, 21.3, 25.8, 19.9, 30.1]`, the temperatures of six days, calculate how many days went above 20 degrees and which ones they were (their positions).

3. **The average of the passing grades.** With `grades = [4.5, 7.0, 5.0, 3.2, 8.8]`, calculate in a single line the average of the passing grades.

4. **Parentheses.** With `x = [-3, 5, 12, 7]`, what does each of these lines give? Which one does what it seems to do? `x[x .> 0 .& x .< 10]` and `x[(x .> 0) .& (x .< 10)]`.

5. **Raising the failing grades.** With `grades = [4.5, 7.0, 5.0, 3.2, 8.8]`, write a line that puts a 5.0 in every grade below 5. Why do you need the dot in `.=`?

6. **Predict.** What are `a` and `grades` at the end?

   ```julia
   grades = [6.0, 9.5, 4.0]
   a = grades[grades .> 5]
   a[1] = 0.0
   ```

::::{div}
:class: afondo
7. **Two ways to choose.** Check that `grades[grades .>= 5] == grades[findall(grades .>= 5)]` with any vector `grades`. What is the advantage of storing `findall(...)` if you are going to use the filter several times on different vectors of the same size?

8. **A view that changes.** With `v = [1, 2, 3, 4, 5]` and `w = @view v[2:4]`, what is `v` after `w .= 0`? And if, instead of `@view`, you had written `w = v[2:4]`?
::::

## Answers

1. `v[1:3]` (`[10, 20, 30]`), `v[end-1:end]` (`[50, 60]`), `v[2:2:end]` (`[20, 40, 60]`) and `v[end:-1:1]` (`[60, 50, 40, 30, 20, 10]`). There is also `reverse(v)`.
2. `count(t .> 20)` gives `3` and `findall(t .> 20)` gives `[3, 4, 6]`.
3. `sum(grades[grades .>= 5]) / length(grades[grades .>= 5])`, which gives `6.933333333333334` (the passing grades are 7.0, 5.0 and 8.8).
4. They both run, and that is the dangerous part. The second one gives `[5, 7]`, which is what you wanted. The first one gives `[5, 12, 7]`: the 12 slips in. Julia reads it as `x .> (0 .& x) .< 10`. Between integers, `&` does exist (it works bit by bit) and `0 & n` is 0 for any `n`, so what is left is `x .> 0`: it only checks that the number is positive. With decimal grades Julia warns you with an error; with integers, it doesn't warn you. So always use parentheses.
5. `grades[grades .< 5] .= 5.0`. The dot says “in each chosen box”: without it, `grades[grades .< 5] = 5.0` gives the error you get when you assign a single value to several boxes.
6. `a` is `[0.0, 9.5]` and `grades` is still `[6.0, 9.5, 4.0]`. A slice, even one from a mask, is a new vector.

::::{div}
:class: afondo
7. They give the same: the mask chooses the boxes with `true`, and `findall` gives their positions. Storing the positions lets you use them again: `idx = findall(grades .>= 5)` and then `students[idx]`, `grades[idx]`, `ages[idx]`… without comparing again.
8. `v` is `[1, 0, 0, 0, 5]`: the view is a window onto boxes 2 to 4 of `v`. With `w = v[2:4]`, `w` is a copy, and `w .= 0` changes `w` but leaves `v` as it was.
::::
