---
title: Errors and testing
subtitle: Catching an error, throwing one of your own and checking with one program that another does what it should
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

Errors have turned up in almost every chapter, always as the end of the road: the `BoundsError` in *Indexing, filters and the dot*, the `KeyError` in *Tuples and dictionaries*, the `MethodError` in *Multiple dispatch*, the `InexactError` in *Your own types*. In *Equations and optimization* you even wrote one: `condition || error("…")`. Each time, Julia stopped on the line with the error and whatever came after it didn't run. And the end of *Memory* left the question: can you keep going?

## The question

Can you **catch** an error and keep going? What is an error to Julia: a message, or something more? How does a function throw an error of its own, with text that says what went wrong? And, if a program can fail, how do you check, with another program, that it does what it should?

## The idea

An error is a **value**, like a number or a vector: it has a type (`ArgumentError`, `KeyError`, `DomainError`…), some fields with what happened, and some text. When something goes wrong, Julia **throws** it: it drops what it was doing, closes the open calls one by one and, if nobody catches it, stops and prints the text. A `try … catch` block is a net: if the error falls inside, the `catch` catches it and the program goes on.

A function can also throw its own errors, with `throw` or `error`, to say that something makes no sense. And **tests** use that same machinery the other way around: `@test` checks that something is true and, if it isn't, lets you know.

:::{important} The error travels outward
An error leaves the line where it happens and goes through all the open calls, from the inside out, until a `catch` catches it or it reaches the main program and stops it. The viewers mark the line where the error was thrown with a dashed border, and show, in a box, the error that each `catch` has caught.
:::

## Building it

### 1 · Catching an error

:::{tip} Predict
`parse(Float64, "seven")` gives an error. Will the loop stop on the third pass? How many grades will there be at the end?
:::

```{code-cell} julia
entries = ["7.5", "9", "seven", "6"]
grades = Float64[]
for t in entries
    try
        push!(grades, parse(Float64, t))
    catch
        println("Not a number: ", t)
    end
end
grades
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/22-errors-and-testing-1.json","config":{"etiqueta":"try · catch","idea":"Whatever goes between try and catch is attempted. If a line gives an error, Julia doesn't stop: it jumps to the catch and goes on from there. What was left of the try doesn't run.","titulo":"Catching an error"}}
```

`parse(Float64, t)` converts a string into a number, and with `"seven"` it can't: it throws an `ArgumentError`. Without the `try`, the program would stop there, as in the earlier chapters. With it, Julia **tries** what goes between `try` and `catch` and, when the error is thrown, goes straight to the `catch` block: it prints the message and the pass ends. The `push!` on that pass never runs, so `"seven"` doesn't get into `grades`. After that, the loop goes on as if nothing had happened: `grades` ends up with three numbers.

The viewer marks the line where the error was thrown (line 5) with a dashed border, and shows, in a box, the error that the `catch` has caught, with its text. Notice that the `try` catches the error from **any** line in its block: that is why it is best to keep it small, only around what may fail.

### 2 · The error is a value

:::{tip} Predict
`grade_of("Carla")` asks the dictionary for a key it doesn't have. What do you think `e` stores? And `r`, after the last `try`?
:::

```{code-cell} julia
grades = Dict("Ana" => 9.0, "Biel" => 4.5)
function grade_of(name)
    try
        return grades[name]
    catch e
        if e isa KeyError
            println("I don't know ", e.key)
            return missing
        end
        rethrow()
    end
end
grade_of("Ana")
grade_of("Carla")
r = try
    sqrt(-4)
catch e
    e
end
typeof(r)
r.val
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/22-errors-and-testing-2.json","config":{"etiqueta":"catch e · isa","idea":"With catch e, the error is stored in e: a value with its type (KeyError, DomainError…) and its fields. You can look at which error it was and decide; if it isn't the one you expected, rethrow lets it go on.","titulo":"The error is a value"}}
```

With `catch e`, the error is stored in the variable `e`, which is local to the `catch`. It isn't a string: it is a **value**, a `KeyError`, with a field, `e.key`, that says which key was missing. The function looks at it with `isa`: if it is a `KeyError`, it prints a message and returns `missing`, the missing piece of data from *Julia as a calculator*. If it were another error, `rethrow()` would let it go on its way, as if the `catch` weren't there: catching an error you don't expect hides the bugs instead of fixing them.

Look at the call too: the error is thrown inside `grade_of`, but the `try` is inside as well, so the function goes on and returns `missing` in the normal way.

The last `try` is used as a value: if `sqrt(-4)` didn't give an error, `r` would be the square root; since it does, it is whatever the `catch` gives, which is the error itself. `typeof(r)` is `DomainError`, the error you get when you ask for something outside the domain of a function, and `r.val` is the number that couldn't be used, `-4.0`. Each type of error has its own fields: `ArgumentError` and `ErrorException` have `msg`, the text; `KeyError` has `key`; `DomainError` has `val` and `msg`.

### 3 · Throwing your own errors

:::{tip} Predict
`average(Int[])` and `passed(12)` throw an error. Which of the two will stop the program, and why won't the other one?
:::

```{code-cell} julia
function average(v)
    if isempty(v)
        throw(ArgumentError("can't take the average of an empty vector"))
    end
    return sum(v) / length(v)
end
function passed(n)
    0 <= n <= 10 || error("the grade $n is not between 0 and 10")
    return n >= 5
end
average([6, 8, 10])
try
    average(Int[])
catch e
    println("Warning: ", e.msg)
end
passed(7.5)
passed(12)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/22-errors-and-testing-3.json","config":{"etiqueta":"throw · error","idea":"A function can throw its own error, with throw and one of Julia's error types, or with error and some text. Whoever calls it decides: catch it or let it stop the program.","titulo":"Throwing your own errors"}}
```

`average` can't take the average of an empty vector (it would be `0 / 0`), so it says so: `throw(ArgumentError("…"))` creates an error of type `ArgumentError`, the one for arguments that aren't valid, and **throws** it. The function is interrupted there, as with any of Julia's errors. Since the call is inside a `try`, the `catch` catches it and prints the text, `e.msg`.

`passed` uses the short form from *Equations and optimization*: `condition || error("…")`. If the grade is between 0 and 10, the `||` doesn't look at what is on the right; if not, `error` throws an `ErrorException` with the text. With 7.5 everything goes well; with 12 the error is thrown, and since that call isn't inside any `try`, the error reaches the main program and stops it: the viewer shows the call `passed(n = 12)`, where it happened.

Which one should you choose? `error("…")` is the quickest to write. `throw` with an error type also says **what kind** of problem it is: `ArgumentError` for an argument that isn't valid, `DomainError` for a number outside what the function accepts, `KeyError` for a key that isn't there. Whoever catches the error can ask about its type, as in section 2, and handle each case in its own way.

### 4 · An error type of your own

:::{tip} Predict
The grade 11.0 isn't valid. What will be printed on that pass, and in what order? Will “Reviewed: 11.0” be printed?
:::

```{code-cell} julia
struct GradeOutOfRange <: Exception
    grade::Float64
end
Base.showerror(io::IO, e::GradeOutOfRange) = print(io, "GradeOutOfRange: ", e.grade, " is not between 0 and 10")
function record!(grades, n)
    0 <= n <= 10 || throw(GradeOutOfRange(n))
    push!(grades, n)
    return nothing
end
grades = Float64[]
for n in [7.5, 11.0, 9.0]
    try
        record!(grades, n)
    catch e
        println("Discarded: ", e.grade)
    finally
        println("Reviewed: ", n)
    end
end
grades
record!(grades, -1.0)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/22-errors-and-testing-4.json","config":{"etiqueta":"<: Exception · finally","idea":"A type of your own that is a subtype of Exception can be thrown as an error, with its fields and its own way of being written. The finally block always runs, whether there is an error or not.","titulo":"An error type of your own"}}
```

`GradeOutOfRange` is a type of your own, like the ones in *Your own types*, but with `<: Exception`: it is a subtype of `Exception`, the abstract type that all of Julia's errors hang from (*The type system*). `throw` would accept any value, but this is how you say that a type is an error. It stores in its field the grade that wasn't valid, so that whoever catches it knows which one it was: `e.grade`.

The `Base.showerror` line tells Julia how to **write** that error. It is a new method for one of Julia's functions, like the methods of `+` in *Multiple dispatch*, and the program never calls it: Julia calls it when it has to show the error. Without it, Julia would write `GradeOutOfRange(-1.0)`.

The `finally` block **always** runs on the way out of the `try`: with 7.5, after the `try`; with 11.0, after the `catch`; and it would also run if the error went on its way. That is why “Reviewed” appears on all three passes, and the one for 11.0 comes after “Discarded”. It is useful for leaving things in order whatever happens: closing a file, switching off a device, giving back something you borrowed.

The last line has no `try`: the `GradeOutOfRange` error stops the program, and Julia writes it with the text from `showerror`.

### 5 · Tests that check for you

:::{tip} Predict
The four tests look right. Will they all pass? Think about the last one: what does `(0.1 + 0.2) / 2` give on a computer?
:::

```{code-cell} julia
using Test
function average(v)
    isempty(v) && throw(ArgumentError("empty vector"))
    return sum(v) / length(v)
end
@test average([6, 8, 10]) == 8
@test average([7]) == 7
@test_throws ArgumentError average(Int[])
@test average([0.1, 0.2]) == 0.15
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/22-errors-and-testing-5.json","config":{"etiqueta":"@test · @test_throws","idea":"@test checks that something is true, and @test_throws that something throws an error. If all goes well, Julia prints “Test Passed”; if not, it explains what failed and stops.","titulo":"Tests that check for you"}}
```

`using Test` loads Julia's testing library, which comes with the language. `@test` is a macro (*Metaprogramming*): it receives the code `average([6, 8, 10]) == 8`, runs it and checks that it gives `true`. If it does, it prints `Test Passed` and the program goes on. `@test_throws ArgumentError average(Int[])` checks the opposite: that the call **throws** an error, and one of that type. The test passes because the error is thrown, and Julia prints below it the type that was thrown (`Thrown`).

The last test fails, and not because of a mistake in the program: `0.1 + 0.2` isn't exactly `0.3` on a computer (*Julia as a calculator*), and the average turns out to be `0.15000000000000002`. Since `@test` is a macro, it has the code as well as the result, and that is why it can explain the failure: it prints the expression (`Expression`) and, below it, the values it was calculated with (`Evaluated`). Then it throws an error, `There was an error during testing`, which stops the program. To compare decimals, the right test uses `≈`, which accepts a very small difference: `@test average([0.1, 0.2]) ≈ 0.15` passes.

A test is a program that checks another program. Once they are written, you can run them every time you change something: if a fix breaks something else, a test will tell you right away, without your having to remember to check it by hand.

::::{div}
:class: afondo
### 6 · Errors and tests, in depth

**The tree of errors.** All of Julia's errors are subtypes of `Exception`: with Julia 1.13 and `Test` loaded, `subtypes(Exception)` (from `InteractiveUtils`) gives more than 60. A `catch e` that doesn't ask about the type catches them all, including the ones you didn't expect, such as a misspelled name (`UndefVarError`). That is why it is good practice to look at the type and use `rethrow()` for the others.

**`@assert`.** `@assert condition "message"` throws an `AssertionError` if the condition is false: `@assert 1 == 2` gives `AssertionError: 1 == 2`. It is for checking something that *should* always be true, not for validating what the user types: the manual warns that, in some modes, Julia may not run them. To validate, use `throw` or `error`.

**An error has a cost.** Throwing and catching an error is slow compared with an `if`. On the test computer, converting the string `"x"` 100,000 times with `parse` inside a `try` took 0.42 s; with `tryparse`, which returns `nothing` instead of throwing an error, it took 0.0014 s, about 300 times less. If failing is normal (reading what someone types, for example), it is better to use a function that tells you with a value: `tryparse(Int, "twelve")` gives `nothing`.

**Where it happened.** Outside the viewer, after the error Julia prints the **stack trace**: the line where it failed and each call that led to it, from the inside out. Inside a `catch`, `catch_backtrace()` gives it as a value.

**`@testset`.** Real tests are grouped in a `@testset "name" begin … end`. Inside, a test that fails doesn't stop the others: at the end, Julia prints a summary (`Test Summary: | Pass  Fail  Total`, with `2  1  3`), and only then does it throw the error `Some tests did not pass: 2 passed, 1 failed, 0 errored, 0 broken.`. The summary also has the time the tests took (with `showtiming = false` it isn't printed). `@test x ≈ y atol = 0.001` sets how much difference is accepted.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia: `try`, `catch` with and without a variable, `else`, `finally`, `throw`, `error`, `rethrow`, Julia's errors as values (`ArgumentError`, `ErrorException`, `KeyError`, `DomainError`, `OverflowError`, `DimensionMismatch`, `DivideError`, with their fields), error types of your own with their `Base.showerror`, and `@test` and `@test_throws`. When there is something it can't do, it tells you so and sends you to the cloud: storing in a variable an error that it can't turn into a value yet (a `BoundsError`, a `MethodError`…), a `return` or a `break` inside a `try` with `finally`, `@testset`, `@assert`, and tests whose report includes the stack trace (a test that gives an error, or a `@test_throws` that receives another type of error).
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Catch | `try … catch e … end` | `try: … except ValueError as e: …` | `tryCatch(…, error = function(e) …)` |
| Always on the way out | `finally` | `finally:` | `finally = …` |
| Throw | `throw(ArgumentError("…"))`, `error("…")` | `raise ValueError("…")` | `stop("…")` |
| The text | `e.msg` | `str(e)` | `conditionMessage(e)` |
| An error of your own | `struct GradeOutOfRange <: Exception … end` | `class GradeOutOfRange(Exception): …` | `structure(class = c("gradeOutOfRange", "error", "condition"), …)` |
| `"seven"` as a number | `parse(Float64, "seven")`: `ArgumentError` | `float("seven")`: `ValueError` | `as.numeric("seven")`: `NA` and a warning |
| Tests | `@test`, `@test_throws` (Test) | `assert`, `pytest`, `unittest` | `expect_equal`, `expect_error` (testthat) |

Python works almost the same way, with other words: `except` instead of `catch` and `raise` instead of `throw`, and the choice of type goes on the same line (`except ValueError`). R separates errors from **warnings**: converting `"seven"` doesn't stop the program, it gives `NA` and prints “NAs introduced by coercion”. Checked with Python 3.13, R 4.3.3 and testthat 3.2.1.
:::

## Connections

- The errors from earlier chapters, such as the `BoundsError` from *Indexing* or the `KeyError` from *Tuples and dictionaries*, and the `DomainError` from `sqrt`, are values with their own type, which a `catch` can catch and look at.
- `condition || error("…")`, from *Equations and optimization*, is the shortest way to throw an error.
- Error types hang from `Exception` in the tree from *The type system*, and an error type of your own is a `struct` from *Your own types*.
- `Base.showerror` is a new method for one of Julia's functions, like the ones for `+` in *Multiple dispatch*.
- `@test` is a macro from *Metaprogramming*: it has the code, and that is why it can print the expression that failed.
- `0.1 + 0.2`, from *Julia as a calculator*, is the reason for comparing decimals with `≈` in tests.

## What is still missing

`using Test` loaded a library that comes with Julia. The ones from other chapters, `DataFrames` or `Plots`, had to be installed first. Where are packages installed, and how does Julia know which version of each one to use? If you share a program, how can whoever receives it be sure of having the same packages, in the same versions? And a package's tests: where do they live, and who runs them? That is the next chapter: *Environments and packages*.

## Exercises

1. **Two attempts.** What does Julia print with `try sqrt(-1) catch; 0.0 end`? And with `try sqrt(4) catch; 0.0 end`? Why don't they give the same?

2. **Looking at the error.** Write `r = try parse(Int, "3.5") catch e e end`. What type is `r`? What does `r.msg` say?

3. **Your first throw.** Write a function `root(x)` that throws `DomainError(x, "there is no real root")` if `x` is negative and returns `sqrt(x)` otherwise. What text does Julia print with `root(-9)`?

4. **Predict.** What does this program print, and in what order?

   ```julia
   try
       println("a")
       error("b")
       println("c")
   catch e
       println(e.msg)
   finally
       println("d")
   end
   ```

5. **Out of chalk.** Define an error type `OutOfStock <: Exception` with a field `product::String`, and a `Base.showerror` that prints `OutOfStock: we have run out of` followed by the product. What does Julia print with `throw(OutOfStock("chalk"))`?

6. **Fix the test.** Change the last test in section 5 so that it passes, without touching the function `average`.

::::{div}
:class: afondo
7. **Without try.** Rewrite section 1 without `try`, using `tryparse`: `tryparse(Float64, t)` gives the number or `nothing`. What is left in `grades`? Why is this version better when failing is normal?

8. **A set of tests.** In the cloud or on your computer, put the tests from section 5 (without `@test_throws`) together in a `@testset "average" showtiming = false begin … end`. What does Julia print? Do all the tests run, even though one fails?
::::

## Answers

1. The first one gives `0.0` and the second `2.0`. A `try` used as a value gives what its block gives if all goes well, and what the `catch` gives if an error is thrown: `sqrt(-1)` throws a `DomainError`, so you get the value from the `catch`; `sqrt(4)` doesn't, so you get the square root.
2. `r` is an `ArgumentError`, and `r.msg` is `invalid base 10 digit '.' in "3.5"`: `parse(Int, …)` doesn't accept the decimal point, because an integer has no decimals.
3. One way:

   ```julia
   function root(x)
       x < 0 && throw(DomainError(x, "there is no real root"))
       return sqrt(x)
   end
   ```

   With `root(-9)`, Julia prints `DomainError with -9:` and, on the next line, `there is no real root`.
4. `a`, `b` and `d`, in that order. `error("b")` interrupts the `try`, so `c` isn't printed; the `catch` prints the text of the error, `b`, and the `finally` runs at the end, as always.
5. One way:

   ```julia
   struct OutOfStock <: Exception
       product::String
   end
   Base.showerror(io::IO, e::OutOfStock) = print(io, "OutOfStock: we have run out of ", e.product)
   ```

   `throw(OutOfStock("chalk"))` stops the program with `OutOfStock: we have run out of chalk`.
6. `@test average([0.1, 0.2]) ≈ 0.15`. `≈` compares accepting a very small difference, the kind that a computer's decimals leave, and the test passes.

::::{div}
:class: afondo
7. One way:

   ```julia
   entries = ["7.5", "9", "seven", "6"]
   grades = Float64[]
   for t in entries
       n = tryparse(Float64, t)
       if n === nothing
           println("Not a number: ", t)
       else
           push!(grades, n)
       end
   end
   grades
   ```

   `grades` is the same, `[7.5, 9.0, 6.0]`. It is better because it doesn't throw or catch any error, which is slow (about 300 times slower on the test computer), and because it makes clear what is expected to fail.
8. Julia prints the failure of the third test (with its `Expression` and its `Evaluated`), then the summary, `Test Summary: | Pass  Fail  Total` with `average | 2  1  3`, and it throws the error `Some tests did not pass: 2 passed, 1 failed, 0 errored, 0 broken.`. Yes: inside a `@testset`, a test that fails doesn't stop the others, and they all run; the error comes at the end, with the count.
::::
