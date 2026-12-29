---
title: Data tables
subtitle: Named columns for filtering, sorting and summarizing, with DataFrames
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

The grades of a class almost always end up in a spreadsheet: one row per student and one column per piece of data, with its name at the top. The names column has text, the years column has whole numbers and the grades column has decimals. And what people do with that spreadsheet is always much the same: keep the students who passed, sort by grade or work out the average of each year.

## The question

A matrix forces all the boxes to be of the same type, and a vector of `Student` forces you to write a loop for every question. Is there a structure that works like the spreadsheet, with named columns, each of its own type? And how do you filter it, sort it and summarize it?

## The idea

A **data table** is a `DataFrame`, from the DataFrames.jl package. You load it with `using DataFrames` and create the table by giving a vector for each column:

```julia
class = DataFrame(name = ["Ana", "Biel"], grade = [9.0, 4.5])
```

Each column is a vector with its name and its type. You read a whole column with a dot, `class.grade`, and one cell with the row and the name of the column, written with a colon in front: `class[2, :grade]`. To filter, you use the same masks as always; to sort, `sort`; and to summarize by groups, `groupby` and `combine`.

:::{important} A table is stored by columns
A `DataFrame` is not a list of rows: it is a group of columns, each one a Julia vector with the same number of boxes. That is why operations on a whole column (adding it up, comparing it with a number) are fast, and why `class.grade` is **the same vector** the table stores, not a copy.
:::

## Building it

### 1 · A table with a name on each column

:::{tip} Predict
The table has 4 students and 3 columns. What will `size(class)` give? And what type will `class.grade` be?
:::

```{code-cell} julia
using DataFrames
class = DataFrame(name = ["Ana", "Biel", "Carla", "Dani"],
                  year = [2, 1, 2, 1],
                  grade = [9.0, 4.5, 7.5, 6.0])
r, c = size(class)
grades = class.grade
biel = class[2, :grade]
class[2, :]
class.age
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/10-data-tables-1.json","config":{"etiqueta":"DataFrame","idea":"A data table has named columns, each with its type. You read a whole column with a dot; one cell with the row and the name of the column, and a whole row with its number and a colon.","titulo":"The class table"}}
```

`using DataFrames` loads the package: until that line, Julia doesn't know what a `DataFrame` is. You create the table by giving a vector to each column, all with the same number of boxes. The statement takes up three lines, but it is only one: Julia keeps reading until the parenthesis is closed.

The viewer draws it as a spreadsheet. At the top, the name of each column and, below it, its type: `String`, `Int64` and `Float64`. Unlike in a matrix, each column has its own type. `size(class)` gives `(4, 3)`: 4 rows and 3 columns.

`class.grade` is the grades column, a `Vector{Float64}` like any other. You ask for one cell with the row and the name of the column, `class[2, :grade]`, which gives 4.5. The name is written `:grade`, with a colon in front: it is a **symbol**, a name that Julia stores just as it is, without looking for a variable with that name.

`class[2, :]` is all of row 2, and the console writes it the way DataFrames writes its tables: the title, the names and types of the columns, and the row with its number. The last line asks for a column that doesn't exist, and Julia stops with ``ArgumentError: column name "age" not found in the data frame; existing most similar names are: "name"``. It even suggests the name that looks most like the one you asked for.

### 2 · Filtering and sorting

:::{tip} Predict
`class.grade .>= 5` is a mask with 4 boxes. What do you think `class[class.grade .>= 5, :]` gives?
:::

```{code-cell} julia
using DataFrames
class = DataFrame(name = ["Ana", "Biel", "Carla", "Dani"],
                  year = [2, 1, 2, 1],
                  grade = [9.0, 4.5, 7.5, 6.0])
passing = class[class.grade .>= 5, :]
second_year = filter(:year => y -> y == 2, class)
ranking = sort(class, :grade, rev = true)
podium = first(ranking, 2)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/10-data-tables-2.json","config":{"etiqueta":"filter · sort","idea":"A mask chooses rows just as in a vector: df[mask, :]. filter keeps the rows in which a column meets a condition, and sort sorts the rows by a column. Each one gives a new table.","titulo":"Passes, second year and ranking"}}
```

`class.grade .>= 5` is the mask `[true, false, true, true]`, and `class[mask, :]` keeps the marked rows and all the columns (the colon). It is the same as in *Indexing, filters and the dot*, but with whole rows: `passing` is a new table with 3 rows, without Biel.

`filter(:year => y -> y == 2, class)` does the same kind of thing in another way: for each row, it takes the value of the `year` column and passes it to the function `y -> y == 2`. It keeps the rows for which the function gives `true`. The arrow `=>` says which column goes to which function.

`sort(class, :grade, rev = true)` sorts the rows by grade, from highest to lowest. The rows move as a whole: each name stays with its year and its grade. And `first(ranking, 2)` keeps the first two.

None of these operations changes `class`: each one creates a new table, like `sort` with a vector.

### 3 · New columns and cells that change

:::{tip} Predict
After the column `passed` is added, Biel's grade is changed to 5.0. Will the `passed` column update by itself?
:::

```{code-cell} julia
using DataFrames
class = DataFrame(name = ["Ana", "Biel", "Carla", "Dani"],
                  year = [2, 1, 2, 1],
                  grade = [9.0, 4.5, 7.5, 6.0])
class.passed = class.grade .>= 5
class[2, :grade] = 5.0
class.passed = class.grade .>= 5
class
class.extra = [1, 2]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/10-data-tables-3.json","config":{"etiqueta":"df.col = …","idea":"Assigning to a column that doesn't exist adds it at the end; assigning to one that exists replaces it. You change one cell with df[row, :column] = value. A calculated column doesn't recalculate itself: you have to calculate it again.","titulo":"A second look at Biel's exam"}}
```

`class.passed = class.grade .>= 5` adds a column at the end of the table, of type `Bool`. It is the same table; it just grows.

`class[2, :grade] = 5.0` changes one cell: a second look at his exam raises Biel's grade. But the `passed` column doesn't change, because it was calculated before. A table is not a spreadsheet with formulas: it stores values. To update it you have to calculate it again, and that is what the next line does, replacing the whole column.

Writing `class` shows the table in the console, with its four columns. The last line tries to add a column with 2 boxes to a table with 4 rows, and Julia won't allow it: ``ArgumentError: New columns must have the same length as old columns``.

### 4 · Grouping and summarizing

:::{tip} Predict
There are three first-year students and three second-year students. How many rows will `by_year` have? And how many columns?
:::

```{code-cell} julia
using DataFrames, Statistics
class = DataFrame(name = ["Ana", "Biel", "Carla", "Dani", "Eva", "Fran"],
                  year = [2, 1, 2, 1, 1, 2],
                  grade = [9.0, 4.5, 7.5, 6.0, 8.0, 5.5])
class_average = mean(class.grade)
by_year = combine(groupby(class, :year), :grade => mean => :average, nrow => :students)
best = combine(groupby(class, :year), :grade => maximum => :top)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/10-data-tables-4.json","config":{"etiqueta":"groupby · combine","idea":"groupby splits the rows into groups according to a column, and combine summarizes each group in one row: :grade => mean => :average applies mean to the grades of each group and calls the resulting column :average.","titulo":"The average of each year"}}
```

`mean` is the average. It isn't available in Julia just like that: it comes in the Statistics package, which is loaded on the same line as DataFrames. The average of the whole class is 6.75.

To get the average of each year you need two steps. `groupby(class, :year)` splits the rows into groups, one for each year. `combine` summarizes each group in a single row. Each summary is written as a chain of arrows: `:grade => mean => :average` means “take the `grade` column, apply `mean` to it and call the result `average`”. `nrow => :students` counts the rows in each group.

`by_year` has one row per year and one column for each thing we asked for: the year, the average and the number of students. The first-year students average 6.166666666666667 and the second-year students 7.333333333333333. With `maximum` instead of `mean` you get the best grade in each year.

This is the question that called for a loop in the previous chapter, here in one line: group, apply a function and combine the results.

### 5 · A column is a vector

:::{tip} Predict
The table is created with the variable `grades`. If you change `grades[2]` afterward, will the table change? And if you change `col`, which comes from `class.grade`?
:::

```{code-cell} julia
using DataFrames
grades = [9.0, 4.5, 7.5]
class = DataFrame(name = ["Ana", "Biel", "Carla"], grade = grades)
grades[2] = 10.0
col = class.grade
col[1] = 0.0
clone = class[:, :grade]
clone[3] = 1.0
class
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/10-data-tables-5.json","config":{"etiqueta":"copies and columns","idea":"When it creates the table, DataFrame copies the vectors. But class.grade gives the column itself, without copying it: changing it changes the table. class[:, :grade] does give a copy.","titulo":"A copy, or the same column?"}}
```

`DataFrame(…)` **copies** the vectors it receives. That is why, when you change `grades[2]`, the table doesn't change: its `grade` column is another vector, with the same values you started with.

`class.grade`, on the other hand, gives the column **itself**. `col` and `class.grade` are the same vector, and the viewer marks it with “↔”. When you change `col[1]`, Ana's grade changes in the table.

If you want a copy to work on without touching the table, use `class[:, :grade]`: the colon in the rows means “all the rows, copied”. `clone[3] = 1.0` doesn't change the table. There is a third form, `class[!, :grade]`, with an exclamation mark: it is like `class.grade`, the column without copying. At the end, the table has Ana's grade changed and the others as they were when it was created.

::::{div}
:class: afondo
### 6 · Inside a table

A `DataFrame` stores a list of columns and an index with their names. Each column is an ordinary Julia vector, with its type. This has two consequences:

- **Working by columns is what's fast.** `mean(class.grade)` goes through a `Vector{Float64}` that is contiguous in memory, as in *Matrices*. Going row by row (`for row in eachrow(class)`) is convenient, but slower: each row jumps from one column to another.
- **The type `DataFrame` doesn't say what is inside.** `typeof(class)` is just `DataFrame`: when a function receives the table, Julia doesn't know in advance what type its columns are. For heavy calculations, the DataFrames documentation recommends a “function barrier”: passing the columns to a function, `weighted_average(class.grade, class.weight)`, which does know that it receives two `Vector{Float64}`.

Real data isn't typed in by hand. With the CSV.jl package, you can save a table to a text file, with one line per row and the columns separated by commas, and read it back:

```julia
using CSV, DataFrames
CSV.write("class.csv", class)
other = CSV.read("class.csv", DataFrame)
```

`CSV.read` works out the type of each column by reading the values: the years come back as `Int64` and the grades as `Float64`.

DataFrames has a lot more: `select` and `transform` to choose and calculate columns, `innerjoin` to join two tables on a common column, `describe(class)` for a summary of each column, `stack` and `unstack` to change the shape of a table. This book's lab reproduces the part this chapter uses (creating, reading, filtering, sorting, `groupby` and `combine`, and the way tables are displayed); for the rest, the cloud has the complete DataFrames.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia (DataFrames) | Python (pandas) | R |
|---|---|---|---|
| Create | `DataFrame(grade = [9.0, 4.5])` | `pd.DataFrame({"grade": [9.0, 4.5]})` | `data.frame(grade = c(9.0, 4.5))` |
| One column | `class.grade` | `students["grade"]` | `class$grade` |
| Filter | `class[class.grade .>= 5, :]` | `students[students["grade"] >= 5]` | `class[class$grade >= 5, ]` |
| Sort | `sort(class, :grade, rev = true)` | `students.sort_values("grade", ascending=False)` | `class[order(-class$grade), ]` |
| Average per group | `combine(groupby(class, :year), :grade => mean)` | `students.groupby("year")["grade"].mean()` | `aggregate(grade ~ year, class, mean)` |
| First row | 1 | 0 | 1 |

All three store tables by columns. In R, `data.frame` comes with the language; in Python and in Julia it is a package, pandas and DataFrames. And in Julia the mask has the dot, `.>=`, as it always does when you compare box by box. (In Python the table can't be called `class`, because that is a word of the language.)
:::

## Connections

- The masks from *Indexing, filters and the dot* choose rows of a table just as they choose boxes of a vector.
- A table is like a matrix in which each column has its own type and its own name, and it is stored, like matrices, by columns.
- A shared column (`col = class.grade`) is the same as `b = a` with a vector; a copy, `class[:, :grade]`, is like `copy`.
- A vector of `Student`, from the previous chapter, stores the class **by rows**; a `DataFrame` stores it **by columns**. In *Performance* you will see why the second way is usually faster.
- In Part III, *Plots* and *Data and statistics* will work with vectors, one for each thing that is measured: just like the columns of this table.

## What is still missing

This table brings Part II to an end: you can now store strings, dictionaries, matrices, types of your own and tables. In *Matrices* you multiplied the grades by the weights to get the final grade. But what about the other way around? If you know the final grades of several students and their grades on each exam, can you find out the weights? That means solving a system of equations, and in Julia you write it with a single slash: `A \ b`. It is the beginning of Part III, in *Linear algebra*.

## Exercises

1. **Your table.** Create a table `cities` with three cities, their province and their population (made up). What do `nrow(cities)` and `names(cities)` give?

2. **Two conditions.** With the table of six students from section 4, keep the first-year students who passed. Remember the parentheses and the `.&` from *Indexing, filters and the dot*.

3. **Sorting by two columns.** What does `sort(class, [:year, :grade])` do with the table of six students? In what order do they come?

4. **Rounding.** Add a column `rounded = round.(class.grade)` to the table of four students. What value do you get for Biel, who has a 4.5? And for Carla, with 7.5?

5. **Passes per year.** With the table of six students, count the passes in each year with `combine`, `groupby` and an anonymous function that uses `count`.

6. **Predict.** What are `class[1, :grade]` and `class[2, :grade]` at the end?

   ```julia
   class = DataFrame(name = ["Ana", "Biel"], grade = [9.0, 4.5])
   v = class.grade
   w = class[:, :grade]
   v[1] = 0.0
   w[2] = 10.0
   ```

::::{div}
:class: afondo
7. **Row by row.** Write a loop `for row in eachrow(class)` that prints `Ana: 9.0`, `Biel: 4.5`… using `row.name` and `row.grade`. To add up the grades, why is `sum(class.grade)` better than a loop over the rows?

8. **There and back.** If you have Julia on your computer or in the cloud, install CSV.jl, save the table of six students with `CSV.write` and read it back with `CSV.read`. Does the comparison `other == class` give `true`? What type is each column?
::::

## Answers

1. For example, `cities = DataFrame(city = ["Lleida", "Girona", "Tarragona"], province = ["Lleida", "Girona", "Tarragona"], population = [140000, 105000, 138000])`. `nrow(cities)` gives `3` and `names(cities)` gives the vector `["city", "province", "population"]`: the names of the columns, as strings.
2. `class[(class.year .== 1) .& (class.grade .>= 5), :]` gives a table with two rows, Dani (6.0) and Eva (8.0). Without the parentheses, the `.&` would be done before the comparisons.
3. It sorts by year and, within each year, by grade: Biel (1, 4.5), Dani (1, 6.0), Eva (1, 8.0), Fran (2, 5.5), Carla (2, 7.5) and Ana (2, 9.0).
4. The column is `[9.0, 4.0, 8.0, 6.0]`. Biel has a 4.0 and Carla an 8.0: `round` rounds ties (grades ending in .5) to the nearest **even** number, and not always up. To always round ties up, use `round.(class.grade, RoundNearestTiesUp)`.
5. `combine(groupby(class, :year), :grade => (g -> count(g .>= 5)) => :passes)` gives 2 passes in the first year (Dani and Eva) and 3 in the second (Ana, Carla and Fran).
6. `class[1, :grade]` is `0.0` and `class[2, :grade]` is `4.5`. `v` is the column itself, so changing it changes the table. `w` is a copy, and changing it doesn't touch the table.

::::{div}
:class: afondo
7. `for row in eachrow(class); println(row.name, ": ", row.grade); end`. To add up, `sum(class.grade)` goes through a single vector of decimals that is contiguous in memory. The loop over the rows goes from column to column on each pass, and Julia doesn't know in advance what type each cell of a row is.
8. Yes: `other == class` gives `true`. The years come back as `Int64` and the grades as `Float64`; the names column uses a string type of CSV.jl's own, which compares just like a `String`. The file has a header line, `name,year,grade`, and one line per student.
::::
