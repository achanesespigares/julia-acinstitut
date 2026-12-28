---
title: Matrices
subtitle: Tables of numbers with two indices, and how Julia stores them
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In a teacher's grade book, the grades are not in a list: they are in a grid. Each row is a student and each column is an exam. To find Biel's grade in the third exam you don't count positions: you go to his row and move along to the third column.

With a grid you can do things you can't do with a list: add up each column to get the average of an exam, add up each row to get a student's total, or give each exam a weight to work out the final grade.

## The question

How do you store a table of numbers in Julia, with rows and columns? How do you read one box, a whole row or a column? And how do you add by rows, by columns, or multiply?

## The idea

A **matrix** is a table of values of the same type, with **two indices**: `A[i, j]` is the box in row `i` and column `j`. You write it in square brackets, with spaces between the columns and semicolons between the rows:

```julia
grades = [9.0 6.5 7.0; 7.5 3.0 8.5]     # 2 rows and 3 columns
```

A colon by itself, `:`, means “everything”: `grades[2, :]` is the whole of row 2, and `grades[:, 1]` is column 1. Almost everything you know about vectors works here: ranges, masks and the dot.

:::{important} Julia stores matrices by columns
In memory, a matrix is a single row of boxes: first column 1, from top to bottom, then column 2, and so on to the last. That is why `vec(A)` gives the values column by column, and `A[5]` is the fifth box in that order. R and Fortran do the same; NumPy and C do it the other way around: they store by rows.
:::

## Building it

### 1 · A table of grades

:::{tip} Predict
`grades` has 4 students and 3 exams. What will `grades[2, 3]` give? And `grades[2, :]`: a number, a vector or a matrix?
:::

```{code-cell} julia
grades = [9.0 6.5 7.0; 7.5 3.0 8.5; 10.0 8.0 9.5; 5.5 6.0 4.0]
r, c = size(grades)
biel = grades[2, 3]
row2 = grades[2, :]
exam1 = grades[:, 1]
slice = grades[1:2, 2:3]
grades[5, 1]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/08-matrices-1.json","config":{"etiqueta":"A[row, column]","idea":"You read a matrix with two indices: first the row and then the column. With two numbers you get one box; with : and a number, a whole row or a whole column; with two ranges, a slice of the table. An index outside the table is an error.","titulo":"The grades of the class"}}
```

The rows are Ana, Biel, Carla and Dani, and the columns are their three exams. You write the matrix row by row: the values in a row are separated by spaces, and the rows by semicolons. Its type is `Matrix{Float64}`, a matrix of decimals, and the viewer draws it as a table with the number of each row and each column.

`size(grades)` gives the tuple `(4, 3)`: 4 rows and 3 columns. Since it is a tuple, it is unpacked into two variables, `r` and `c`. For a single dimension, `size(grades, 1)` gives the rows and `size(grades, 2)` the columns.

With two numbers you get one box: `grades[2, 3]` is Biel's row and the column of the third exam, `8.5`. With the colon you get a whole line. `grades[2, :]` is row 2 and `grades[:, 1]` is column 1, and both are **vectors**: they no longer have two dimensions.

With two ranges, `grades[1:2, 2:3]`, you get a slice of the table that is still a matrix, 2 × 2. As when you index a vector with a range, it is a **copy**: changing it doesn't change `grades`.

The last line asks for row 5, which doesn't exist, and Julia stops with ``BoundsError: attempt to access 4×3 Matrix{Float64} at index [5, 1]``. The message gives the size of the matrix and the two indices.

### 2 · Changing boxes, rows and columns

:::{tip} Predict
`grades[:, 3] .+= 0.5` gives the whole class an extra half point in the third exam. What will happen on the last line, which tries to put a 10 in the whole of row 1 with an `=` without a dot?
:::

```{code-cell} julia
grades = [9.0 6.5 7.0; 7.5 3.0 8.5; 10.0 8.0 9.5; 5.5 6.0 4.0]
grades[2, 2] = 5.0
grades[:, 3] .+= 0.5
grades[4, :] = [6.0, 6.5, 5.0]
grades[1, :] = 10.0
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/08-matrices-2.json","config":{"etiqueta":"= versus .=","idea":"You change one box with =. For a row or a column there are two ways: give it as many values as it has boxes, or spread a single value with the dot (.=, .+=). A single value with = is not enough.","titulo":"Correcting the grades"}}
```

`grades[2, 2] = 5.0` changes one box, as in a vector: after a second look at Biel's exam, his 3.0 goes up to a 5.0. It is the same matrix; only that box changes.

`grades[:, 3] .+= 0.5` adds 0.5 to each box of column 3. The dot makes the addition spread box by box, and the result is stored in the same boxes. Look at the console: Julia prints a `view`, a **view** of the four boxes that have just changed.

You can also change a whole row in one go by giving it as many values as it has boxes: `grades[4, :] = [6.0, 6.5, 5.0]` replaces Dani's three grades.

The last line doesn't work. `grades[1, :] = 10.0` tries to put **one** number in **three** boxes, and Julia won't guess what you want: ``ArgumentError: indexed assignment with a single value to possibly many locations is not supported; perhaps use broadcasting `.=` instead?`` What you wanted is `grades[1, :] .= 10.0`, with the dot: spread the 10 over the whole row.

### 3 · Adding by rows or by columns

:::{tip} Predict
`sum(grades)` adds up the twelve grades. What do you think `sum(grades; dims=1)` will give: a number, a vector or a matrix?
:::

```{code-cell} julia
grades = [9.0 6.5 7.0; 7.5 3.0 8.5; 10.0 8.0 9.5; 5.5 6.0 4.0]
total = sum(grades)
per_exam = sum(grades; dims=1)
per_student = sum(grades; dims=2)
averages = per_exam / 4
best = maximum(grades; dims=1)
passes = sum(grades .>= 5; dims=1)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/08-matrices-3.json","config":{"etiqueta":"sum(A; dims = 1)","idea":"dims says which dimension the sum goes along: dims = 1 goes down the rows and leaves a row with the result for each column; dims = 2 goes across the columns and leaves a column with the result for each row. The result is still a matrix.","titulo":"Averages per exam, totals per student"}}
```

By itself, `sum(grades)` adds up all the boxes: 84.5. But the interesting thing about a table is adding it up in parts, and that is what the keyword `dims` is for: the **dimension** the sum goes along.

`dims=1` goes along the first dimension, the rows: it goes down each column and adds it up. The result, `per_exam`, has a single row with the sum for each exam: 32.0, 23.5 and 29.0. `dims=2` goes along the columns: it goes across each row and gives a single column with each student's total.

Look at the type: `per_exam` is not a vector but a 1 × 3 matrix, and `per_student` is a 4 × 1 matrix. Julia keeps both dimensions so that the result fits the table it comes from. If you want a vector, use `vec(per_student)`.

The other functions that summarize work in the same way. `per_exam / 4` gives the averages: 8.0, 5.875 and 7.25. `maximum(grades; dims=1)` gives the best grade in each exam. And `grades .>= 5` is a matrix of `true` and `false`, a mask, which counts the passes when you add it up by columns: 4, 3 and 3.

### 4 · Giving the exams a weight: the matrix product

:::{tip} Predict
The three exams count for 25%, 25% and 50%. To get each student's final grade, should you use `grades * weights` or `grades .* weights`?
:::

```{code-cell} julia
grades = [9.0 6.5 7.0; 7.5 3.0 8.5; 10.0 8.0 9.5; 5.5 6.0 4.0]
weights = [0.25, 0.25, 0.5]
final_grades = grades * weights
by_hand = grades[1, 1] * weights[1] + grades[1, 2] * weights[2] + grades[1, 3] * weights[3]
each_part = grades .* weights'
grades * grades
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/08-matrices-4.json","config":{"etiqueta":"* versus .*","idea":"The * without a dot is the matrix product from algebra: each row is multiplied box by box by the vector and added up. It gives each student's final grade. With the dot, .*, it only multiplies box by box, without adding.","titulo":"The final grade"}}
```

`grades * weights` is the **matrix product**: for each row, Julia multiplies its boxes by those of the vector and adds them up. Ana's row gives 9.0 · 0.25 + 6.5 · 0.25 + 7.0 · 0.5 = 7.375, and `by_hand` checks it step by step. The result, `final_grades`, is a vector with one final grade per student.

To be multiplied, the pieces have to **fit**: each row of `grades` has 3 boxes, and `weights` has 3 too. In general, an r × n matrix times an n × c matrix gives an r × c one: the number of columns of the first has to be the number of rows of the second.

`grades .* weights'` is something else. The apostrophe turns `weights`, a column, into a row (this is the **transpose**), and the dot multiplies box by box: each grade by the weight of its exam, without adding. `each_part` is the 4 × 3 table with what each exam contributes for each student. If you add up each row, you are back at `final_grades`.

The last line tries `grades * grades`: 4 × 3 times 4 × 3. The rows of the first have 3 boxes and the columns of the second have 4. They don't fit, and Julia explains it: ``DimensionMismatch: incompatible dimensions for matrix multiplication: tried to multiply a matrix of size (4, 3) with a matrix of size (4, 3). The second dimension of the first matrix: 3, does not match the first dimension of the second matrix: 4.``

### 5 · By columns: how Julia stores a matrix

:::{tip} Predict
`A` is `[1 2 3; 4 5 6]`. In what order will its numbers come in `vec(A)`? And if you change a box of `B`, which comes from `reshape`, will `A` change?
:::

```{code-cell} julia
A = [1 2 3; 4 5 6]
v = vec(A)
fifth = A[5]
B = reshape(v, 3, 2)
B[1, 1] = 100
A
P = permutedims(A)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/08-matrices-5.json","config":{"etiqueta":"vec · reshape","idea":"In memory, a matrix is a row of boxes ordered by columns. vec shows it as a vector and reshape reads it with another shape, without copying anything: they share their boxes with the original matrix. permutedims, on the other hand, makes a copy with the rows and the columns swapped.","titulo":"One row of boxes, read by columns"}}
```

`vec(A)` gives the six numbers as a vector, and not in the order in which you read them, 1, 2, 3, 4, 5, 6, but in the order in which Julia stores them: **by columns**, 1, 4, 2, 5, 3, 6. First it goes down column 1, then column 2 and then column 3.

That order explains `A[5]`: with a single index, a matrix is read as that row of boxes, and the fifth one is the 3. This is the **linear index**. It isn't used much, but when you see `A[A .> 8]` on a matrix, the result comes in this order.

`reshape(v, 3, 2)` reads the same six boxes as a matrix with 3 rows and 2 columns, filling it by columns too. And here comes the surprise: neither `vec` nor `reshape` copies anything. `B`, `v` and `A` are three different objects that look at the **same boxes** in memory. When you change `B[1, 1]`, `v[1]` and `A[1, 1]` change.

`permutedims(A)` does make a new matrix: the 3 × 2 one whose rows are the columns of `A`. It is the transpose, but copied. Changing `P` doesn't change `A`.

::::{div}
:class: afondo
### 6 · Why the order of the boxes matters

The fact that the matrix is stored by columns is not a minor detail. The processor doesn't read memory box by box, but in chunks of 64 bytes, eight `Float64` numbers. If you go through a matrix by columns, you use every bit of each chunk it brings. If you go by rows, you jump from one column to another and almost the whole chunk is wasted.

```julia
function by_columns(A)
    s = 0.0
    for j in axes(A, 2), i in axes(A, 1)    # the inner index, i, is the one for the rows
        s += A[i, j]
    end
    s
end
```

With a 5000 × 5000 matrix, on the computer this book was written on, `by_columns` took 0.019 seconds, and the same sum by rows took 0.21: about ten times longer. The Julia manual sums it up in a rule: in a matrix stored by columns, the first index is the one that should change fastest. In a double loop, the **inner** index should be the **first** one, the one for the rows.

Three more consequences:

- **`A'` doesn't copy.** The apostrophe gives a **view**, of type `Adjoint`: a way of reading `A` with the rows and the columns swapped. If you change `A` later, the view sees it. With `B = [1 2; 3 4]`, `t = B'` and `B[1, 2] = 20`, `t` becomes `[1 3; 20 4]`. For an independent copy, use `permutedims(B)` or `collect(B')`.
- **The matrix product is expensive.** For two n × n matrices you have to do n³ multiplications: with n = 1000, a billion. Julia doesn't do them with a triple loop but with **BLAS** (OpenBLAS), a library tuned for each processor. Multiplying two 1000 × 1000 matrices took it 0.03 seconds; a triple loop written in Julia took 0.9.
- **BLAS adds in an order of its own.** To go fast, it splits the additions into blocks that depend on the processor. With decimals, adding in another order can change the last digit, so `A * B` may not give exactly the same on two computers. That is why this book's lab only calculates a product of decimals when the result is exact in any order, as with grades and weights that go in halves and quarters. If it isn't, it tells you so and invites you to try it in the cloud with real Julia.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python (NumPy) | R |
|---|---|---|---|
| Create | `[1 2; 3 4]` | `np.array([[1, 2], [3, 4]])` | `matrix(c(1, 3, 2, 4), nrow = 2)` |
| One box | `A[1, 2]` | `A[0, 1]` | `A[1, 2]` |
| One row | `A[1, :]` | `A[0, :]` | `A[1, ]` |
| Size | `size(A)` | `A.shape` | `dim(A)` |
| Sum of each column | `sum(A; dims=1)` | `A.sum(axis=0)` | `colSums(A)` |
| Matrix product | `A * B` | `A @ B` | `A %*% B` |
| Box by box | `A .* B` | `A * B` | `A * B` |
| Order in memory | by columns | by rows | by columns |

In NumPy, `*` multiplies box by box and the matrix product is `@`; in Julia it is just the opposite, and the dot always makes it plain to see. R counts from 1 and stores by columns, like Julia: `matrix(c(1, 3, 2, 4), nrow = 2)` fills the matrix column by column.
:::

## Connections

- The indices, ranges and masks from *Vectors and ranges* and from *Indexing, filters and the dot* work in each dimension of a matrix.
- The dot spreads an operation over the boxes, and with matrices it also stretches a row or a column so that it fits: `grades .* weights'`.
- `vec` and `reshape` share boxes just as `b = a` shared a vector: different names that look at the same memory. Views such as `A'` will come back in *Memory: copies and views*.
- In *Linear algebra*, matrices are inverted, systems are solved and determinants are calculated. In *Data tables*, the columns will have names and each one its own type. And in *Performance*, the order of memory will come back.

## What is still missing

A matrix stores the grades, but only the grades: all its boxes have to be of the same type, and the students' names don't fit. How do you store a whole student, with her name, her year and her grades, and give that type a name so that you can write functions that work with students? You need a new type, one of your own: you will see it in [Your own types](09-your-own-types.md).

## Exercises

1. **The multiplication table.** Build `table = [i * j for i in 1:9, j in 1:9]`. What is in `table[7, 8]`? How do you get the whole 7 times table?

2. **The identity.** Build the 3 × 3 identity matrix, with ones on the diagonal and zeros elsewhere, using a comprehension and the ternary operator.

3. **Failed exams per student.** With the chapter's `grades` matrix, count how many exams each student has failed. What shape is the result?

4. **The transpose by hand.** With `A = [1 2 3; 4 5 6]`, build its transpose with a comprehension, without using `permutedims` or `'`, and use `==` to check that it matches `permutedims(A)`.

5. **The order matters.** With `M = [1 2; 3 4]` and `N = [0 1; 1 0]`, calculate `M * N` and `N * M` by hand and then in Julia. Are they equal?

6. **Predict.** What is `A` at the end?

   ```julia
   A = [1 2; 3 4]
   v = vec(A)
   v[2] = 30
   A
   ```

::::{div}
:class: afondo
7. **Going by rows.** Write `by_rows(A)`, the same sum as `by_columns` but with the loop over the columns on the inside. In what order does each function visit the boxes of `[1 2 3; 4 5 6]`? Give the list of linear indices.

8. **The product with three loops.** Write a function `product(A, B)` that calculates the matrix product with three loops, adding into `C[i, j]` the products `A[i, k] * B[k, j]`, and check that `product(M, N) == M * N`. How many multiplications does it do for two n × n matrices?
::::

## Answers

1. `table[7, 8]` is `56`, row 7 and column 8. The 7 times table is row 7, `table[7, :]`: `[7, 14, 21, 28, 35, 42, 49, 56, 63]`. Since the table is symmetric, column 7, `table[:, 7]`, works too.
2. `[i == j ? 1 : 0 for i in 1:3, j in 1:3]` gives `[1 0 0; 0 1 0; 0 0 1]`. With two loops separated by a comma, the comprehension creates a matrix: the first one goes along the rows and the second along the columns.
3. `sum(grades .< 5; dims=2)` gives `[0; 1; 0; 1;;]`: Biel has failed one (the 3.0) and Dani another (the 4.0). It is a 4 × 1 matrix, a single column: `dims=2` adds up each row and leaves one box per student.
4. `[A[j, i] for i in 1:3, j in 1:2]` gives a 3 × 2 matrix in which box `[i, j]` is box `[j, i]` of `A`. `[A[j, i] for i in 1:3, j in 1:2] == permutedims(A)` gives `true`.
5. `M * N` is `[2 1; 4 3]` and `N * M` is `[3 4; 1 2]`. They are not equal: multiplying by `N` on the right swaps the columns of `M`, and on the left, its rows. The matrix product is not commutative.
6. `A` is `[1 2; 30 4]`. `vec(A)` doesn't copy: it shares its boxes with `A`, in column order, so `v[2]` is `A[2, 1]`, the 3, which becomes 30.

::::{div}
:class: afondo
7. With `for i in axes(A, 1), j in axes(A, 2)`, `by_rows` visits `A[1, 1]`, `A[1, 2]`, `A[1, 3]`, `A[2, 1]`… which in memory are boxes 1, 3, 5, 2, 4, 6: it keeps jumping. `by_columns` visits 1, 2, 3, 4, 5, 6, one after another. Both give the same sum, 21.0.
8. With `r, n = size(A)`, `c = size(B, 2)`, `C = zeros(eltype(A), r, c)` and three loops, `for j in 1:c, i in 1:r, k in 1:n; C[i, j] += A[i, k] * B[k, j]; end`, the function gives `true` when you compare it with `M * N`. It does n multiplications for each of the n × n boxes: n³ in total.
::::
