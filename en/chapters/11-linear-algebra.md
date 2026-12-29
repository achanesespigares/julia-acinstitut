---
title: Linear algebra
subtitle: Systems of equations with a slash, and the difference between decimals and fractions
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Matrices* you calculated each student's final grade by multiplying the matrix of grades by the vector of weights: `grades * weights`. Each final grade is a sum, `0.25 · exam 1 + 0.25 · exam 2 + 0.5 · exam 3`, and a matrix times a vector does all those sums at once.

That calculation goes in one direction: from the weights to the final grades. Linear algebra also studies the way back.

## The question

The school office has the grades from Ana's, Biel's and Carla's three exams, and their three final grades. What it has lost is the weight of each exam. Can the weights be recovered from that data? And how do you ask Julia for them?

## The idea

If the weights are `w₁`, `w₂` and `w₃`, each student gives one equation: their three grades times the three weights add up to their final grade. Three students, three equations and three unknowns. Written with matrices, it is `A * w = b`: the matrix of grades `A` times the unknown vector `w` gives the vector of final grades `b`. This is a **system of linear equations**.

In Julia, you solve a system with the **backslash**:

```julia
w = A \ b
```

It reads “`A` dividing `b` from the left”: the vector that, multiplied by `A`, gives `b`. Julia doesn't calculate the inverse of `A` to do that. It rearranges the equations and solves for the unknowns one by one, as you do by hand, with a method called LU factorization.

`\` and `inv` are always available. The rest of the tools (the determinant `det`, the dot product `dot`, the length of a vector `norm` and the identity matrix `I`) are in the LinearAlgebra package. It comes with Julia, so you don't have to install it, but you do have to load it with `using LinearAlgebra`.

:::{important} Decimals or fractions
With decimals, Julia solves systems with LAPACK, a very fast library that rounds at each step: the last digit of the result may be a little off, and it may change from one computer to another. With fractions (`//`), the calculations are exact: `A \ b` gives the exact solution, with no rounding.
:::

## Building it

### 1 · The dot product and the norm

:::{tip} Predict
`dot(ana, weights)` multiplies each of Ana's grades by its weight and adds it all up. What number will you get? You calculated it in *Matrices*.
:::

```{code-cell} julia
using LinearAlgebra
ana = [9.0, 6.5, 7.0]
weights = [0.25, 0.25, 0.5]
final = dot(ana, weights)
same = ana' * weights
carla = [10.0, 8.0, 9.5]
d = norm(carla - ana)
len = norm([3, 4])
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/11-linear-algebra-1.json","config":{"etiqueta":"dot · norm","idea":"The dot product multiplies two vectors box by box and adds up: dot(u, v), or u' * v. The norm is the length of a vector: the square root of the sum of the squares.","titulo":"The final grade, again"}}
```

`using LinearAlgebra` loads the package. `dot(ana, weights)` is the **dot product**: `9.0 · 0.25 + 6.5 · 0.25 + 7.0 · 0.5`, which gives 7.375, Ana's final grade. `ana' * weights` is the same thing written as in *Matrices*: `ana'` is a row, and a row times a column gives a single number.

`norm(v)` is the **norm** of a vector, its length: the square root of the sum of the squares of its boxes. `norm([3, 4])` gives 5.0, like the hypotenuse of a right triangle with legs 3 and 4. Even if the boxes are integers, the norm is a `Float64`, because it involves a square root.

`norm(carla - ana)` measures how far Carla's grades are from Ana's. The difference is `[1.0, 1.5, 2.5]` and its norm is the square root of 9.5, about 3.08 points. It is the distance between the two points in a three-dimensional space, with one dimension per exam.

### 2 · Two equations, one slash

Before the weights, a small system. Two notebooks and one pen cost €5 (five euros); four notebooks and three pens cost €11. How much does each thing cost?

:::{tip} Predict
All the data is integers: the matrix `A` and the vector `b`. What type will the solution `x` be?
:::

```{code-cell} julia
A = [2 1; 4 3]
b = [5, 11]
x = A \ b
A * x
A * x == b
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/11-linear-algebra-2.json","config":{"etiqueta":"A \\ b","idea":"A system of equations is a matrix times an unknown vector: A * x = b. You solve it with the backslash, x = A \\ b. To check it, you multiply A by the solution.","titulo":"Notebooks and pens"}}
```

Each row of `A` is an equation: `2x₁ + x₂ = 5` and `4x₁ + 3x₂ = 11`, where `x₁` is the price of a notebook and `x₂` the price of a pen. `A \ b` gives `[2.0, 1.0]`: the notebook costs €2 and the pen €1.

The solution is a `Vector{Float64}`, even though all the data is integers. Solving for the unknowns involves dividing, and Julia converts the matrix to decimals before it starts. That is why `A * x` gives `[5.0, 11.0]`, with decimals, and even so `A * x == b` gives `true`: `5.0 == 5` is true in Julia, because `==` compares the values, not the types.

### 3 · The weights of the exams, exactly

Now for the question of the chapter. The grades are the ones from *Matrices*, and the final grades came from the weights 0.25, 0.25 and 0.5. Will Julia recover them?

:::{tip} Predict
`Rational.(grades)` converts each grade into an exact fraction: 6.5 becomes `13//2`. How do you think Julia will write the weights?
:::

```{code-cell} julia
grades = [9.0 6.5 7.0; 7.5 3.0 8.5; 10.0 8.0 9.5]
final_grades = [7.375, 6.875, 9.25]
A = Rational.(grades)
b = Rational.(final_grades)
w = A \ b
Float64.(w)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/11-linear-algebra-3.json","config":{"etiqueta":"fractions","idea":"Rational.(x) converts each decimal into the exact fraction it stores. With a matrix of fractions, A \\ b does all the calculations without rounding and gives the exact solution.","titulo":"The lost weights"}}
```

`Rational.(grades)` applies `Rational` to each box, with the dot from *Indexing, filters and the dot*. Decimals ending in .5, .25 or .375 are stored exactly in binary, so their fractions are exact too: 6.5 is `13//2` and 7.375 is `59//8`. The matrix `A` is of type `Matrix{Rational{Int64}}`.

With fractions, Julia solves the system with exact additions, subtractions, multiplications and divisions, as on paper. `w` turns out to be `[1//4, 1//4, 1//2]`: the same weights as before, with no error at all. `Float64.(w)` turns them into decimals, `[0.25, 0.25, 0.5]`.

Why not solve it directly with decimals? You can, and you get `[0.25, 0.25, 0.5]` or something extremely close to it, depending on your computer. With decimals Julia rounds at each step, and the last digits may be a little off. You will see this in the “In depth” section.

### 4 · Is there always a solution?

:::{tip} Predict
In the matrix `B`, the first row is twice the second. What do you think will happen when you solve `B \ [1, 2]`?
:::

```{code-cell} julia
using LinearAlgebra
A = [2 1; 4 3]
dA = det(A)
B = [2 4; 1 2]
dB = det(B)
x = B \ [1, 2]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/11-linear-algebra-4.json","config":{"etiqueta":"det","idea":"The determinant tells you whether a square system has a unique solution: it does if det(A) is not 0. If it is 0, A \\ b can't solve for the unknowns and gives a SingularException.","titulo":"Two parallel lines"}}
```

`det(A)` is the **determinant** of `A`. In a 2 × 2 matrix it is `2 · 3 − 1 · 4 = 2`. If it isn't 0, the system has a unique solution, and `A \ b` finds it.

In `B`, the first equation is `2x₁ + 4x₂ = 1` and the second is `x₁ + 2x₂ = 2`. If you multiply the second one by 2, you get `2x₁ + 4x₂ = 4`: the same left side as the first one, but with a different result. No pair of numbers satisfies both. If you draw them, they are two parallel lines, which never cross. `det(B)` is 0.0.

`B \ [1, 2]` tries, and as it solves for the unknowns it finds a 0 where the number it has to divide by should be. Julia stops with ``SingularException: matrix is singular; factorization failed. Zero pivot found at index 2``. A **singular** matrix is a square matrix whose determinant is 0.

### 5 · The identity and the inverse

:::{tip} Predict
The inverse of `A` is the matrix that, multiplied by `A`, gives the identity. Will `inv(A) * b` give the same as `A \ b`?
:::

```{code-cell} julia
using LinearAlgebra
A = [2//1 1; 4 3]
Ainv = inv(A)
A * Ainv == I
I
x = Ainv * [5, 11]
y = A \ [5, 11]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/11-linear-algebra-5.json","config":{"etiqueta":"inv · I","idea":"inv(A) is the inverse: A * inv(A) is the identity I, the matrix with ones on the diagonal. inv(A) * b solves the system, but A \\ b does it without calculating the inverse.","titulo":"The inverse of the notebooks"}}
```

`A = [2//1 1; 4 3]` is the matrix of the notebooks, but with fractions: one box with a fraction is enough for Julia to convert them all. `inv(A)` is its **inverse**, with the boxes `3//2`, `-1//2`, `-2//1` and `1//1`. If you typed `Ainv` in the console, Julia would show it as `[3//2 -1//2; -2 1]`: inside a matrix of fractions, it leaves out the `//1`.

`A * Ainv == I` gives `true`. `I` is the **identity matrix**: ones on the diagonal and zeros elsewhere. It is to matrices what 1 is to numbers, because `A * I` is `A`. Julia writes it as `true*I` because it has no fixed size: it takes the size of the matrix it works with.

`Ainv * [5, 11]` and `A \ [5, 11]` give the same, `2//1` and `1//1`: the price of the notebook and that of the pen, now as fractions. But the backslash doesn't calculate the inverse: it solves for the unknowns directly, and with decimals it is faster and more accurate. The usual thing is to use `\` and keep `inv` for when you really need the inverse matrix.

::::{div}
:class: afondo
### 6 · The last digit

You can also look for the weights from section 3 with decimals, without going through fractions. On the computer this book was written on, Julia 1.13 gives:

```julia
using LinearAlgebra
grades = [9.0 6.5 7.0; 7.5 3.0 8.5; 10.0 8.0 9.5]
grades \ [7.375, 6.875, 9.25]   # [0.25, 0.25, 0.5]
det(grades)                     # -56.12500000000001
grades * inv(grades) == I       # false
grades * inv(grades) ≈ I        # true
```

The weights are exact here (on another computer the last digits may change), but the determinant should be exactly −56.125 (with fractions, `det(Rational.(grades))` gives `-449//8`). And `grades * inv(grades)` is not exactly the identity: one box is `0.9999999999999996` and another is `-1.1102230246251565e-16`. It is the rounding from *Julia as a calculator*, which builds up step by step. NumPy, with the same matrix, gives another determinant: `-56.12500000000005`. That is why, to compare results with decimals, you use `≈` (`isapprox`), which accepts a very small difference.

**What `\` does internally.** Julia factorizes `A` into two triangular matrices, `L` and `U`, and solves for the unknowns with them, from top to bottom and from bottom to top. To avoid dividing by small numbers, which make the errors bigger, it rearranges the rows and always divides by the largest number in the column: this is **partial pivoting**. You can see it with `lu`:

```julia
F = lu([2.0 1; 4 3])
F.L    # [1.0 0.0; 0.5 1.0]
F.U    # [4.0 3.0; 0.0 -0.5]
F.p    # [2, 1]: row 2 goes first, because it starts with 4
```

**More equations than unknowns.** With the four students from *Matrices* there are four equations and three weights. `A \ b` with a 4 × 3 matrix doesn't give an error: it looks for the weights that best satisfy the four equations, by **least squares**, with another factorization, QR. With the four exact final grades, it gives `[0.25000000000000056, 0.24999999999999983, 0.4999999999999996]`.

**`\` is better than `inv`.** With a random 1000 × 1000 matrix, on the computer this book was written on, `inv(A) * b` took about twice as long as `A \ b`, and its error (`norm(A * x - b)`) was twice as large. Calculating the whole inverse is more work than solving for a single solution.

**Fractions have a limit too.** A `Rational{Int64}` stores the numerator and the denominator as 64-bit integers, and in long calculations they can grow a lot. The inverse of the 15 × 15 Hilbert matrix (`[1//(i + j - 1) for i in 1:15, j in 1:15]`) already gives an `OverflowError`. With `big(1)//(i + j - 1)`, the fractions use `BigInt` and have no limit, at the cost of going more slowly.

**And in the lab.** Since LAPACK adds in an order that changes from one computer to another, the lab only solves systems, determinants and inverses of decimals when all the calculations are exact in any order: for example, when the numbers you have to divide by are powers of two, as with the notebooks and pens. With fractions it always solves them, as long as the numbers don't grow so much that Julia could give an `OverflowError`. For everything else, and for `lu`, `qr`, `rank` or eigenvalues, the cloud has the complete Julia.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python (NumPy) | R |
|---|---|---|---|
| Solve `A x = b` | `A \ b` | `np.linalg.solve(A, b)` | `solve(A, b)` |
| Determinant | `det(A)` | `np.linalg.det(A)` | `det(A)` |
| Inverse | `inv(A)` | `np.linalg.inv(A)` | `solve(A)` |
| Dot product | `dot(u, v)` or `u' * v` | `u @ v` | `sum(u * v)` |
| Norm | `norm(v)` | `np.linalg.norm(v)` | `norm(v, "2")` |
| Exact fractions | `Rational.(A) \ Rational.(b)` | another package (SymPy) | another package (gmp) |

All three use LAPACK internally with decimals, so they give the same results except in the last digit. Python has exact fractions (`fractions.Fraction`), but NumPy doesn't solve systems with them. And in R, `MASS::fractions` only writes a decimal as the closest fraction: `fractions(1/3 + 1e-10)` gives `1/3`, even though the number isn't that.
:::

## Connections

- The product of a matrix and a vector, from *Matrices*, is the left side of a system. `A \ b` goes the other way.
- `ana'` is the transposed view from *Matrices*: a row. A row times a column is the dot product.
- The fractions from *Julia as a calculator* (`1//3`) are what make this chapter's calculations exact. The rounding in `0.1 + 0.2` is the same one that throws off the last digit of `det`.
- `I` is a value of a type of LinearAlgebra's own, `UniformScaling`, like the ones in *Your own types*. Its own method for `*` makes `A * I` give `A`.
- The speed of `\` compared with `inv`, and why the order of the calculations matters, will come back in *Performance*.

## What is still missing

A system of two equations is two lines. The solution is the point where they cross; if they are parallel, there is no solution; if they are the same line, there are infinitely many. The determinant tells you with a number, but a drawing tells you at a glance. How do you draw a line in Julia, or the points in a table, or a function? That is the next chapter, *Plots*.

## Exercises

1. **The movie tickets.** Four adult tickets and two child tickets cost €32, and one adult ticket and one child ticket cost €10. Set up the system as `A * x = b` and solve it with `\`.

2. **Checking.** Multiply the matrix from exercise 1 by the solution. Does it give `b`? What does `A * x == b` give?

3. **Biel and Dani.** Biel's grades are `[7.5, 3.0, 8.5]` and Dani's are `[5.5, 6.0, 4.0]`. What is Biel's final grade with the weights `[0.25, 0.25, 0.5]`? What is the distance between the two sets of grades, with `norm`?

4. **For which value?** For which value of `k` does the system with the matrix `[2 1; 4 k]` not have a unique solution? Check it with `det`.

5. **The inverse with fractions.** Calculate the inverse of `M = [4//1 2; 1 1]`. Is `M * inv(M) == I`? What does `inv(M) * [32, 10]` give?

6. **Predict.** What does each line print?

   ```julia
   using LinearAlgebra
   A = [1 0; 0 2]
   A \ [3, 4]
   det(A)
   A * I == A
   ```

::::{div}
:class: afondo
7. **More students than exams.** With the 4 × 3 matrix from *Matrices* and the four final grades `[7.375, 6.875, 9.25, 4.875]`, calculate `w = grades \ final_grades` in the cloud or on your computer. Do you get the exact weights? What does `round.(w, digits = 2)` give?

8. **The Hilbert matrix.** `H = [1//(i + j - 1) for i in 1:4, j in 1:4]` is a matrix famous for how badly it gets along with decimals. Calculate `inv(H)`. Then, in the cloud or on your computer, calculate `inv(Float64.(H))`. Are they equal?
::::

## Answers

1. With `x₁` as the price of the adult ticket and `x₂` as that of the child ticket: `A = [4 2; 1 1]`, `b = [32, 10]` and `A \ b` gives `[6.0, 4.0]`. The adult ticket costs €6 and the child ticket €4.
2. `A * x` gives `[32.0, 10.0]`, with decimals, and `A * x == b` gives `true`: Julia compares the values, not the types.
3. `dot([7.5, 3.0, 8.5], [0.25, 0.25, 0.5])` gives `6.875`, Biel's final grade. `norm([7.5, 3.0, 8.5] - [5.5, 6.0, 4.0])` is the norm of `[2.0, -3.0, 4.5]`, the square root of 33.25: `5.766281297335398`.
4. The determinant is `2k − 4`, which is 0 when `k = 2`: `det([2 1; 4 2])` gives `0.0`. The second equation is then twice the first (if the result is twice as big too, there are infinitely many solutions; if not, there are none). With any other `k` there is a unique solution; for example, `det([2 1; 4 3])` gives `2.0`.
5. `inv(M)` is `[1//2 -1; -1//2 2]`. `M * inv(M) == I` gives `true`, and `inv(M) * [32, 10]` gives `[6, 4]` (Julia writes `Rational{Int64}[6, 4]`): the prices from exercise 1, exactly.
6. `A \ [3, 4]` gives `[3.0, 2.0]`: since the matrix is diagonal, each equation has a single unknown and Julia only divides. `det(A)` gives `2.0`, the product of the diagonal. `A * I == A` gives `true`.

::::{div}
:class: afondo
7. `w` turns out to be `[0.25000000000000056, 0.24999999999999983, 0.4999999999999996]` on the computer this book was written on (the last digits may change on yours). With four equations, Julia looks for the best solution by least squares with the QR factorization, and the rounding leaves its mark. `round.(w, digits = 2)` gives `[0.25, 0.25, 0.5]`.
8. `inv(H)` is exact and all its boxes are whole numbers: `[16 -120 240 -140; -120 1200 -2700 1680; 240 -2700 6480 -4200; -140 1680 -4200 2800]`. With decimals, the boxes come close but don't match: on the computer this book was written on, box `[2, 2]` is `1199.999999999904` instead of 1200, and `inv(Float64.(H)) == inv(H)` gives `false`. With the 8 × 8 matrix, some box is already off by more than 8 (and on other computers, by more than 100).
::::
