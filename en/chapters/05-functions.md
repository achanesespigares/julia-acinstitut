---
title: Functions
subtitle: Giving a piece of code a name, passing it data and getting a result back
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In a spreadsheet you don't write out the average of a column cell by cell: you type `=AVERAGE(B2:B30)`. Someone once wrote down how to calculate an average, gave it a name, and since then all you have to say is the name and which cells to use. If you change the grades tomorrow, the formula calculates again by itself.

## The question

How do you give a piece of code a name, so that you can use it as many times as you need, with different data each time? And what happens to the variables created inside it?

## The idea

A **function** is a piece of code with a name that receives some data, the **arguments**, and returns a result:

```julia
function verdict(grade)
    # … the same if as in the previous chapter …
end
```

To use it, you **call** it with a particular value: `verdict(7.5)`. Inside, `grade` is 7.5. When the function finishes, it returns the value that `return` indicates, or the value of the last line it ran.

Each call has **its own space** for variables. What is created inside a function can't be seen outside, and it disappears when the function finishes.

:::{important} One call, one space of its own
The variables of a function are **local**: two functions can each have a variable called `total` without getting in each other's way, and neither touches the `total` of the main program. Vectors are the exception: a function that receives a vector can change its boxes, and the change can be seen outside. By convention, in Julia those functions have a `!` at the end of their name, like `push!`.
:::

## Building it

### 1 · The first function

:::{tip} Predict
There is only one definition of `verdict`, and two calls. How many times does the `if` inside it run?
:::

```{code-cell} julia
function verdict(grade)
    if grade >= 9
        return "excellent"
    elseif grade >= 7
        return "good"
    elseif grade >= 5
        return "pass"
    else
        return "fail"
    end
end
a = verdict(7.5)
b = verdict(4.0)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/05-functions-1.json","config":{"etiqueta":"function · return","idea":"Lines 1 to 11 only store the recipe: nothing runs. Each call opens a new space, where grade has the value it was given, and return sends the string back to the line that made the call.","titulo":"Define once, call many times"}}
```

The first eleven lines **define** the function: Julia stores the recipe under the name `verdict` and doesn't run anything yet. The viewer shows it on the first step: `verdict` appears in the memory, like any other variable.

On line 12 things get interesting. `verdict(7.5)` jumps into the function with a new space in which `grade` is 7.5. The `if` reaches `return "good"`, and `return` does two things at once: it ends the function on the spot and sends that value back to line 12, which stores it in `a`. The call's space disappears, along with its `grade`. On line 13 it all happens again with 4.0: a new space, another trip through the `if`, another result.

The function has **one parameter**, `grade`, which is the name it uses to refer to the data. On each call, that name receives a different **argument**: 7.5, 4.0 or whatever it may be.

### 2 · The short form, and arguments with a name

:::{tip} Predict
0.6 × 7 + 0.4 × 9 is 7.8. What will Julia write in `f1`?
:::

```{code-cell} julia
average(v) = sum(v) / length(v)
final_grade(exam, coursework; weight = 0.6) = weight * exam + (1 - weight) * coursework
m = average([9.0, 6.5, 4.0])
f1 = final_grade(7.0, 9.0)
f2 = final_grade(7.0, 9.0; weight = 0.8)
final_grade(7.0, 9.0, 0.8)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/05-functions-2.json","config":{"etiqueta":"f(x) = … · ; weight = 0.6","idea":"A short function is written like a formula. The arguments after the semicolon have a name and a default value: if you don't give them, they take that value. And you can only give them by name.","titulo":"In one line"}}
```

When a function fits on one line, you write it as in mathematics: `average(v) = sum(v) / length(v)`. It is exactly the same as a one-line `function … end`.

`final_grade` has two ordinary arguments, `exam` and `coursework`, which are given **in order**. After the semicolon comes `weight = 0.6`, a **keyword argument** with a default value. If you don't give it, it is 0.6; if you want another value, you write it with its name: `weight = 0.8`. The viewer writes the call as `final_grade(weight = 0.6, exam = 7.0, coursework = 9.0)`, with the weight first: that is how Julia stores keyword arguments internally, before the others.

`f1` turns out to be `7.800000000000001` and not 7.8. It is the rounding of decimals you saw in the first chapter: 0.6 and 0.4 can't be stored exactly in binary, and the error shows up in the last digit.

The last line gives the weight without its name, as a third ordinary argument, and Julia complains: `no method matching final_grade(::Float64, ::Float64, ::Float64)`. The function only takes two arguments without a name. The full message, in the REPL, suggests the right form, `final_grade(::Any, ::Any; weight)`: the weight goes with its name.

### 3 · What happens inside stays inside

:::{tip} Predict
There are two variables called `total`. What is the value of the one in the main program at the end?
:::

```{code-cell} julia
total = 100
function add_grades(v)
    total = 0.0
    for x in v
        total += x
    end
    return total
end
s = add_grades([9.0, 6.5])
total
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/05-functions-3.json","config":{"etiqueta":"local scope","idea":"The total inside the function is local: it starts with the call, grows to 15.5 and disappears on the way back. The total of the main program is 100 the whole time.","titulo":"Two totals that never touch"}}
```

Inside `add_grades`, `total = 0.0` creates a **local** variable, which has nothing to do with the `total = 100` outside. The viewer draws both at once: the program's, in the main memory, and the call's, in the function's frame. The loop adds 9.0 and 6.5 to the one inside; the one outside knows nothing about it. On the way back, the local one disappears and `total` is still 100.

This fixes the problem from the previous chapter, the loop that failed when you ran it from a file. Inside a function there is no ambiguity: everything you assign is local, both in the REPL and in a file. That is why serious Julia code always lives inside functions. It is one of the first performance tips in the official manual: any code whose performance matters should be inside a function.

### 4 · Changing a vector from the inside

:::{tip} Predict
Both functions receive the same vector. Which of them really changes it?
:::

```{code-cell} julia
function pass_all!(v)
    for i in eachindex(v)
        if v[i] < 5
            v[i] = 5.0
        end
    end
    return nothing
end
function try_to_change(v)
    v = [0.0, 0.0]
    return v
end
grades = [9.0, 4.0, 3.0]
pass_all!(grades)
r = try_to_change(grades)
grades
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/05-functions-4.json","config":{"etiqueta":"the ! convention","idea":"v[i] = 5.0 changes a box of the vector that came in, which is the same one as grades. v = [0.0, 0.0] only makes the local name v point to a new vector: grades knows nothing about it.","titulo":"Changing the boxes or changing the name"}}
```

When you call `pass_all!(grades)`, Julia doesn't copy the vector: inside the function, `v` is **another name for the same vector** as `grades`, like `b = a` in the chapter on vectors. That is why `v[i] = 5.0` changes the boxes of `grades`, and at the end `grades` is `[9.0, 5.0, 5.0]`.

`try_to_change` does something else. `v = [0.0, 0.0]` doesn't touch any box: it creates a new vector and puts the local label `v` on it. `grades` still points to the vector it had before. The function returns the new vector, which ends up in `r`, and `grades` doesn't change.

Julia doesn't require the `!` in the name; it is a **convention** to warn whoever reads the code: this function changes its arguments. `push!`, `sort!` and `fill!` follow it. `sort(v)`, without `!`, returns a new sorted vector and leaves `v` as it was. `pass_all!` returns `nothing`, the value that says “there is nothing here”, because its job is the change, not a result.

### 5 · Functions are values too

:::{tip} Predict
In chapter 2 you used the dot with `sqrt.(grades)`. Will it work with a function of your own?
:::

```{code-cell} julia
verdict(grade) = grade >= 5 ? "passed" : "not passed"
grades = [9.0, 4.0, 7.5]
c = verdict.(grades)
passing = filter(x -> x >= 5, grades)
n = count(x -> x >= 5, grades)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/05-functions-5.json","config":{"etiqueta":"f.(v) · x -> …","idea":"verdict.(grades) calls the function once per box and puts the results together in a vector. x -> x >= 5 is a function with no name, written in the place where it is used.","titulo":"The dot works for your functions too"}}
```

The dot you met with `sqrt.(grades)` works for **any** function, your own included. `verdict.(grades)` calls it three times, once per box, and puts the three strings together in a vector. The viewer shows the three calls.

`x -> x >= 5` is an **anonymous function**: a function with no name, written in the place where you need it. It reads “the function that takes each `x` to `x >= 5`”. `filter` keeps the boxes for which the function gives `true`, and `count` counts them. It is the same as `grades[grades .>= 5]` and `count(grades .>= 5)` from chapter 3, written another way.

The fact that you can pass a function as an argument to another function, like any number or vector, is an idea that goes a long way. You will see it everywhere: `map`, `sort(v; by = …)`, `findfirst(f, v)`…

::::{div}
:class: afondo
### 6 · One name, many methods

In Julia, a function can have several versions depending on **the type** of its arguments. Each version is called a **method**:

```julia
describe(x::Int) = "an integer"
describe(x::Float64) = "a decimal"
describe(x) = "something else"

describe(3)       # "an integer"
describe(3.0)     # "a decimal"
describe("a")     # "something else"
```

`x::Int` reads “`x`, which has to be an `Int`”. When you call `describe`, Julia looks at the type of **all** the arguments and chooses the most specific method that fits. This is called **multiple dispatch**, and it is the central idea of the language. `methods(describe)` lists the 3 methods. `methods(+)` lists those of addition: in Julia 1.13, 190. Adding integers, adding decimals, adding fractions and adding matrices are different methods of the same function `+`.

That is why the function `h(x) = 2x` works with `3`, with `1.5` and with `1//2`: Julia **compiles a specialized version** for each type the first time you use it. The first call with a new type takes a little longer, because it compiles; the ones that follow run at the speed of machine code. You will see this in *Multiple dispatch* and in *Performance*.

### Returning several values

A function can return a tuple, and whoever calls it can split it into several variables:

```julia
extremes(v) = (minimum(v), maximum(v))
mn, mx = extremes([6.5, 9.0, 4.0])     # mn = 4.0, mx = 9.0
```

Deep down it still returns **a single** value, the tuple `(4.0, 9.0)`; it is the assignment that splits it up, just as `for (name, grade)` did with the pairs from `zip`.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Define | `function f(x) … end` | `def f(x):` | `f <- function(x) {…}` |
| In one line | `f(x) = 2x` | `def f(x): return 2*x` | `f <- function(x) 2*x` |
| Anonymous | `x -> 2x` | `lambda x: 2*x` | `\(x) 2*x` |
| Without `return` | returns the last line | returns `None` | returns the last line |
| Apply to each box | `f.(v)` | `[f(x) for x in v]` | `sapply(v, f)` |
| Does the vector outside change? | yes, if you change boxes (`!`) | yes, if you change boxes | no: R copies when you modify |

Julia and Python pass vectors in the same way: the function receives the same vector, not a copy. R makes a copy as soon as the function modifies the vector, so the one outside never changes.
:::

## Connections

- Functions bring Part I to a close. You now have the four pieces of any program: values, collections, decisions and repetitions, and names for pieces of code.
- The methods and the multiple dispatch in the “In depth” section are the heart of Part IV: *The type system* and *Multiple dispatch*.
- The fact that a function receives the same vector and not a copy will come back in *Memory: copies and views*.

## What is still missing

So far, almost everything has been numbers. But the students' names are **strings**, and a string is a collection too: a collection of letters. How do you get the initial of a name, put it in uppercase, count how many times a letter appears or split a sentence into words? Part II starts with [Strings and characters](06-strings.md).

## Exercises

1. **Squared.** Define `square(x) = x^2` and apply it to `[1, 2, 3]` with the dot. What type is the result?

2. **Counting the passes.** Write a function `passed(grade)` that returns `true` or `false`. Use it with `count` to find out how many grades in `[9.0, 4.0, 7.5, 3.0]` pass.

3. **The extremes.** Write `extremes(v)` so that it returns the minimum and the maximum of a vector at the same time, and store the two in different variables with a single assignment.

4. **Predict.** What are `y` and `x` at the end?

   ```julia
   x = 10
   function f()
       x = 1
       return x + 1
   end
   y = f()
   ```

5. **Predict.** What is `w` at the end? What does `g!(w)` return?

   ```julia
   function g!(v)
       push!(v, 0)
   end
   w = [1, 2]
   g!(w)
   ```

6. **A default greeting.** Define `greet(name = "world")` so that it returns `"Hello, "` followed by the name. What do `greet()` and `greet("Ana")` give? Here the default value goes without a semicolon: it is an ordinary argument, given in order, but you can leave it out.

::::{div}
:class: afondo
7. **Recursive factorial.** A function can call itself. Define `fact(n) = n <= 1 ? 1 : n * fact(n - 1)` and calculate `fact(20)` and `fact(21)`. What happens to the second one? Compare it with `factorial(21)`, Julia's own function.

8. **Two methods.** Define `area(r) = π * r^2` for a circle and `area(b, h) = b * h` for a rectangle. What do `area(1.0)` and `area(2, 3)` give? How many methods does `methods(area)` list? How does Julia know which one to use?
::::

## Answers

1. `square.([1, 2, 3])` gives `[1, 4, 9]`, a `Vector{Int64}`: integers squared are still integers.
2. `passed(grade) = grade >= 5` and `count(passed, [9.0, 4.0, 7.5, 3.0])`, which gives `2`. Notice that you give `count` the function without parentheses: the name, not a call.
3. `extremes(v) = (minimum(v), maximum(v))` and `mn, mx = extremes([6.5, 9.0, 4.0])`: `mn = 4.0` and `mx = 9.0`.
4. `y` is `2` and `x` is still `10`. The `x = 1` inside `f` is local.
5. `w` is `[1, 2, 0]`: `push!` changes the vector that comes in, which is the same one as `w`. `g!(w)` returns whatever its last line returns, `push!(v, 0)`, which is the vector itself: `[1, 2, 0]`.
6. `greet(name = "world") = "Hello, $name"`. `greet()` gives `"Hello, world"` and `greet("Ana")` gives `"Hello, Ana"`.

::::{div}
:class: afondo
7. `fact(20)` gives `2432902008176640000`. `fact(21)` gives `-4249290049419214848`: the result doesn't fit in an `Int64` and it **wraps around**, as in the first chapter, without any warning. `factorial(21)`, on the other hand, refuses: ``OverflowError: 21 is too large to look up in the table; consider using `factorial(big(21))` instead``.
8. `area(1.0)` gives `3.141592653589793` and `area(2, 3)` gives `6`. `methods(area)` lists 2 methods. Julia chooses by the **number** of arguments (and, in general, by their types): with one, the circle's method; with two, the rectangle's.
::::
