---
title: Metaprogramming
subtitle: Code is data too, and you can look at it, change it and run it
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Data tables* you wrote `class[2, :grade]`, with a **symbol**: a name that Julia stores just as it is, without looking for a variable with that name. And since then, words with an `@` in front have kept turning up: `@formula` in *Data and statistics*, `@which` in *Multiple dispatch*, `@time` and `@eval` in *Performance*. The end of that chapter left a clue: `@time` doesn't receive a value, but the code itself.

## The question

How can a program hold a piece of code in its hand without running it? What shape does that code have internally? Can you change it, or build it piece by piece, and run it later? And what is a macro really, such as `@time`?

## The idea

Before running anything, Julia reads the text of the program and turns it into a **tree**: each operation is a node, with its data hanging below it. `a + b * 2` is a `+` node with two branches, `a` and another node, `b * 2`. That tree is a Julia value like any other, of type `Expr`: you can store it in a variable, look at it, change it and, whenever you like, **run** it with `eval`.

Writing `:( … )` around a piece of code gives its tree instead of its result. Inside, `$x` puts in the **value** `x` has at that moment. And a **macro** is a function that receives code and returns code: Julia runs it when it reads the line, and puts the code it returns in its place.

:::{important} A program that writes programs
To Julia, code is just another piece of data, of type `Expr`. A program can make code, change it and run it: this is **metaprogramming**. The viewers draw each expression as the tree that Julia stores in memory.
:::

## Building it

### 1 · Code as data

:::{tip} Predict
`a` and `b` don't exist. Will the first line give an error? And if it doesn't, what do you think `ex` stores?
:::

```{code-cell} julia
ex = :(a + b * 2)
typeof(ex)
ex.head
ex.args
ex.args[3]
typeof(ex.args[2])
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/20-metaprogramming-1.json","config":{"etiqueta":"expressions","idea":"With :( … ) around it, Julia doesn't calculate a + b * 2: it stores the code. It is a tree of type Expr, with a head that says what kind of code it is and some arguments (args) that hang from it.","titulo":"An expression is a tree"}}
```

The first line doesn't give an error, even though `a` and `b` don't exist, because nothing is calculated. The colon and the parentheses, `:( … )`, ask Julia for the code itself: `ex` is an **expression**, of type `Expr`. The viewer draws it as the tree that Julia stores. At the top, the **head** (`ex.head`), `:call`: it is a call to a function. Below it, its **arguments** (`ex.args`), in order: the function being called, `:+`, and the two pieces of data it is applied to, `:a` and another expression, `:(b * 2)`.

`ex.args` is a real vector, a `Vector{Any}`, with three boxes. `ex.args[3]` is another `Expr`, with its own head `:call` and its three arguments: `:*`, `:b` and `2`. That is why it is a tree: some expressions hang from others. The multiplication is lower down than the addition because it is done first; the tree already contains the order of the operations, without parentheses.

The leaves are **symbols**, like the `:grade` in *Data tables*: `typeof(ex.args[2])` is `Symbol`. A symbol is a name that hasn't been looked up. In the tree, `:a` isn't the value of `a` but the name `a`, which will be looked up when the code runs.

### 2 · Running and changing code

:::{tip} Predict
`eval(ex)` runs the expression. After its first argument is changed to `:*`, what will `eval(ex)` give the second time?
:::

```{code-cell} julia
x = 10
ex = :(x + 1)
eval(ex)
ex.args[1] = :*
ex
eval(ex)
other = Expr(:call, :-, :x, 3)
eval(other)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/20-metaprogramming-2.json","config":{"etiqueta":"eval","idea":"eval runs an expression as if its code were written in the main program, with the values of that moment. And since an Expr is an object you can change, the same ex gives another result after you touch one of its arguments.","titulo":"Running an expression"}}
```

`eval(ex)` runs the code stored in `ex`, `x + 1`, and gives `11`: it looks up `x` in the main program, where it is 10. It is the same as if the line said `x + 1`.

`ex.args[1] = :*` changes the first box of the arguments, the function being called. The viewer marks the leaf that changes: the tree is the same object, but now it is `:(x * 1)`. An `Expr` can be changed internally, like a vector, and the second time `eval(ex)` gives `10`.

`Expr(:call, :-, :x, 3)` builds an expression **piece by piece**: first the head and then the arguments, in the same order in which they appear in the tree. It is the same expression as writing `:(x - 3)`, and `eval(other)` gives `7`. Written like this, without `:( … )`, an expression can be made from pieces that are only known once the program is already running.

### 3 · Building code with `$`

:::{tip} Predict
The only difference between `no_dollar` and `with_dollar` is a `$`. What does each one store? And after the loop, what will `total` look like?
:::

```{code-cell} julia
n = 3
no_dollar = :(x ^ n)
with_dollar = :(x ^ $n)
total = :(0)
for i in 1:3
    total = :($total + $i)
end
total
eval(total)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/20-metaprogramming-3.json","config":{"columnas":["i","total"],"etiqueta":"interpolation","fila_en":"fin_iteracion","idea":"Inside :( … ), $n doesn't leave the name n: it puts in the value n has at that moment. In the loop, $total puts in the expression from the previous pass, which becomes a branch of the new one: the tree grows upward.","titulo":"Putting values into code"}}
```

`no_dollar` stores the name `n`: the tree has the leaf `:n`, which would be looked up when it runs. `with_dollar` stores the number `3`, the value `n` had when the line was written. This is **interpolation**, with the same `$` as in the strings from *Strings and characters*: there, `"$n"` puts the value of `n` into a string, and here, into a piece of code.

The loop builds a sum piece by piece. `total` starts out as `:(0)`, which isn't an expression but the number 0: a number by itself doesn't need a tree. On each pass, `:($total + $i)` makes a **new** expression, with the `total` from the previous pass as its first branch and the value of `i` as its second. The viewer shows the tree growing upward: `0 + 1`, then `(0 + 1) + 2` and then `((0 + 1) + 2) + 3`.

Julia writes the parentheses because that is how the tree is: each addition hangs from the next. If you wrote `0 + 1 + 2 + 3` yourself, Julia would read it as a single call to `+` with four arguments, a flatter tree. Both give `6` with `eval`, but they aren't the same code.

### 4 · A macro of your own

:::{tip} Predict
`@tell x + 1` has to print the text `x + 1` and its value. Could an ordinary function do that, `tell(x + 1)`? What would it receive?
:::

```{code-cell} julia
macro tell(ex)
    return :(println($(string(ex)), " = ", $(esc(ex))))
end
x = 5
@tell x + 1
@tell x * x - 1
@macroexpand @tell x + 1
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/20-metaprogramming-4.json","config":{"etiqueta":"macros","idea":"A macro receives the code of the line without running it, as an Expr, and returns other code, which Julia runs in its place. @macroexpand shows that code without running it.","titulo":"Code that receives code"}}
```

An ordinary function would receive `6`: Julia calculates `x + 1` before calling it, and the text `x + 1` is lost. You write a **macro** with `macro` instead of `function`, and it receives the code without calculating it: with `@tell x + 1`, the argument `ex` is the expression `:(x + 1)`.

`@tell` returns another expression, a call to `println` with three things: the text of the code, `string(ex)`, which is `"x + 1"`; the separator `" = "`; and the code itself, `esc(ex)`. Julia runs that code instead of the line, and `x + 1 = 6` appears in the console. With `@tell x * x - 1`, `x * x - 1 = 24`. This is what `@show`, which comes with Julia, does.

`@macroexpand` shows the code the call turns into, without running it: `:(Main.println("x + 1", " = ", x + 1))`. `esc(ex)` marks the caller's code: it stays just as it is, `x + 1`, and it is calculated with the caller's `x`. The rest is the macro's code, and Julia puts in front of it the module where it is defined, `Main.println`: that way, the macro always uses Julia's `println`, even if the function it is called from has a variable with the same name. This is the **hygiene** of macros.

### 5 · Code that writes functions

:::{tip} Predict
The program doesn't write `double(x) = 2 * x` anywhere. After the loop, will `double` exist? And `triple` and `quadruple`?
:::

```{code-cell} julia
for (name, factor) in [:double => 2, :triple => 3, :quadruple => 4]
    @eval $name(x) = $factor * x
end
double(5)
triple(5)
quadruple(2.5)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/20-metaprogramming-5.json","config":{"etiqueta":"@eval","idea":"On each pass, @eval builds the code of a function, with that pass's name and factor, and runs it. Running the code of a definition means defining the function: the loop writes three functions.","titulo":"A loop that defines functions"}}
```

`@eval` is `eval` with the `:( … )` already included: it interpolates the `$`s and runs the result. On the first pass, `name` is the symbol `:double` and `factor` is `2`, so the code that is built is `double(x) = 2x`, and running it means **defining** the function `double`. The viewer shows how it appears in the memory. On the second pass `triple` is defined, and on the third, `quadruple`.

After that they are functions like any other: `double(5)` gives `10`, `triple(5)` gives `15` and `quadruple(2.5)` gives `10.0`. The viewer doesn't go into them when they are called, because their code isn't in the program: the program wrote it while it was running.

Julia builds itself like this in many places. In its own code, `Base`, there are `@eval` loops that go through a list of operators (`:+`, `:-`, `:*`…) and define the same method for all of them, instead of writing it once per operator. They are the methods from *Multiple dispatch*, written by a program.

::::{div}
:class: afondo
### 6 · Beyond a single line

**`quote … end`.** For a piece of code with several lines, `:( … )` isn't enough, and you use a `quote … end` block. Its `Expr` has the head `:block`, and before each line Julia stores which line of the file it comes from (a `LineNumberNode`): error messages use this to say where something failed. Real macros usually return a block like this.

**`Meta.parse` and `dump`.** `Meta.parse("x^2 + 1")` reads a string as Julia would read it and gives its expression, `:(x ^ 2 + 1)`, without running it. `dump(ex)` prints the whole tree, level by level, with the type of each leaf:

```julia
julia> dump(:(a + b * 2))
Expr
  head: Symbol call
  args: Array{Any}((3,))
    1: Symbol +
    2: Symbol a
    3: Expr
      head: Symbol call
      args: Array{Any}((3,))
        1: Symbol *
        2: Symbol b
        3: Int64 2
```

**When a macro does its work.** A macro runs when the code is **read**, not when it is run. If `@tell` is inside a loop with a thousand passes, Julia expands it only once, before starting the loop, and what it repeats a thousand times is the code that the macro returned. That is why a macro can prepare work with no cost on each pass, as `@.`, which you will see in a moment, does when it puts in the dots.

**Hygiene, in depth.** If a macro assigns a variable without `esc`, as in `macro set_zero(n) :($n = 0) end`, Julia changes its name to one that nobody can type: `@macroexpand @set_zero z` gives something like `:(var"#1#z" = 0)`, and afterward `z` still doesn't exist. That way, a macro doesn't overwrite by surprise the variables of whoever uses it. With `$(esc(n)) = 0`, the assignment belongs to the caller, and `@set_zero z` creates `z`.

**Julia's macros.** Many of Julia's tools are macros: `@time` and `@btime` wrap a stopwatch around the code; `@show` is like `@tell`; `@view` and `@views` turn the slices of a matrix into views (the next chapter); `@.` puts the dot on all the operations in a line (`@. y = 2x + 1`); `@assert` checks a condition and, if it fails, says which one; `@test`, from the testing library `Test`, shows both sides of a comparison that fails. Even so, the style guide in the Julia manual warns against overusing them: if something can be a function, a function is better. You only need a macro when you have to work with the code, not with its values.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia: `:( … )` with `$`, `Expr`, `eval`, `Meta.parse`, `dump`, macros that return an expression with `esc`, `@macroexpand` and `@eval`. The lab writes expressions exactly as Julia does, checked with hundreds of random expressions. When there is something it can't do, it tells you so and sends you to the cloud: `quote … end` blocks, macros that assign to a variable, macros that print something while they are being expanded and macros inside other macros.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Code as data | `:(a + b * 2)`, of type `Expr` | `ast.parse("a + b * 2", mode="eval")`, a tree from the `ast` module | `quote(a + b * 2)`, of class `"call"` |
| Its pieces | `ex.args`: `:+`, `:a`, `:(b * 2)` | `BinOp(left=Name(id='a', …), op=Add(), right=BinOp(…))` | `as.list(e)`: `` `+` ``, `a`, `b * 2` |
| Run it | `eval(ex)` | `eval(compile(tree, "<e>", "eval"))` | `eval(e)` |
| Put in a value | `:(x ^ $n)` | build the nodes by hand | `bquote(x ^ .(n))` |
| Receive the code of an argument | a macro, `macro tell(ex)` | you can't: a function receives values | `substitute(x)` inside the function |

R is very much like Julia: it stores `a + b * 2` as a call to `` `+` `` with two arguments, and its functions can keep the code of what they receive, because R doesn't calculate the arguments until they are used. Python also reads its code as a tree, but in another way, with many classes of nodes (`BinOp`, `Name`, `Constant`), and it has no macros: a Python decorator transforms a function that is already made, not its code. Checked with Python 3.13 and R 4.3.3.
:::

## Connections

- The symbols from *Data tables*, such as `:grade`, are the leaves of the trees in this chapter: names that haven't been looked up yet.
- The `$` in the strings from *Strings and characters* and the one in expressions do the same thing: put a value from now into something that is being written.
- The methods from *Multiple dispatch* can be defined with an `@eval` loop, as Julia itself does with the operators.
- `@time`, from *Performance*, is a macro: it receives the code, wraps a stopwatch around it and runs it.
- An `Expr` can be changed internally, like a vector from *Vectors and ranges*: `ex.args` is a `Vector{Any}`, and `ex.args[1] = :*` changes a box.

## What is still missing

In section 3, each new `total` stored inside it the one from the previous pass, without copying it. So if you change that branch later, does the outer expression change too? When does an assignment make a copy, and when does it just give the same object another name? And `@view`, another macro, promises slices of a matrix that don't copy anything. That is the next chapter: *Memory: copies and views*.

## Exercises

1. **Another tree.** Write `ex = :(2x + 3y)`. How many arguments does it have? What is `ex.args[2]`, and what type is it? Draw the tree before you look at it.

2. **Changing the leaves.** With `x = 10`, `y = 5` and `ex = :(x + 1)`, do `ex.args[2] = :y` and evaluate `ex`. Then `ex.args[3] = 100`. What does Julia print when it shows `ex` each time? And what does `eval(ex)` give?

3. **Predict.** With `k = 2`, write `e1 = :(k * 10)` and `e2 = :($k * 10)`. Then set `k = 5`. What do `eval(e1)` and `eval(e2)` give? Why don't they give the same?

4. **A product.** Copy the loop from section 3, but start with `p = :(1)` and build `:($p * $i)` for `i` from 1 to 4. How does Julia write `p` at the end? What does `eval(p)` give?

5. **Your macro.** Write a macro `@square ex` that returns the code squared, with `esc`. What does `@square x + 1` give with `x = 3`? And `@macroexpand @square x + 1`? Look at the parentheses.

6. **A shared branch.** Write `a = :(0 + 1)` and `b = :($a + 2)`. Then set `a.args[1] = :*`. Does `b` change? What does `eval(b)` give?

::::{div}
:class: afondo
7. **Generating methods.** With an `@eval` loop over `[:add2 => :+, :subtract2 => :-]`, define `add2(a, b)` and `subtract2(a, b)`, which apply the operator to their two arguments. Hint: `$op(a, b)`. What do `add2(5, 3)` and `subtract2(5, 3)` give?

8. **Hygiene.** In the cloud or on your computer, define `macro set_zero(n) return :($n = 0) end` and try `@macroexpand @set_zero z`, and then `@set_zero z` and `z`. Do the same with `$(esc(n)) = 0` instead of `$n = 0`. What changes?
::::

## Answers

1. Three arguments: `:+`, `:(2x)` and `:(3y)`. `ex.args[2]` is `:(2x)`, another expression, of type `Expr`: the multiplication `2 * x`, which Julia writes joined together, `2x`, as in the program. The tree is a `:call` node with the function `:+` and two branches, each one a `:call` with `:*`, the number and the letter.
2. With `ex.args[2] = :y`, Julia writes `:(y + 1)` and `eval(ex)` gives `6`. With `ex.args[3] = 100`, it writes `:(y + 100)`, and `eval(ex)` gives `105`. Each change touches one leaf of the same tree.
3. `eval(e1)` gives `50` and `eval(e2)` gives `20`. `e1` stores the name `k`, which is looked up when it runs, when it is already 5. `e2` stores the number 2, the value `k` had when it was built: Julia writes it as `:(2 * 10)`.
4. Julia writes it as `:((((1 * 1) * 2) * 3) * 4)`, and `eval(p)` gives `24`, the factorial of 4.
5. One way:

   ```julia
   macro square(ex)
       return :($(esc(ex))^2)
   end
   ```

   `@square x + 1` gives `16`, and `@macroexpand @square x + 1` gives `:((x + 1) ^ 2)`. Nobody wrote the parentheses: the addition hangs from the power in the tree, and Julia adds them when it writes it. That is the difference from gluing strings together: `"x + 1" * "^2"` would give `x + 1^2`, which is something else.
6. Yes: `b` becomes `:(0 * 1 + 2)`, and `eval(b)` gives `2`. `b` didn't store a copy of `a`, but the same expression, as a branch. When you change `a` internally, the branch of `b` changes. (Julia no longer writes the parentheses, because multiplication comes before addition.)

::::{div}
:class: afondo
7. One way:

   ```julia
   for (name, op) in [:add2 => :+, :subtract2 => :-]
       @eval $name(a, b) = $op(a, b)
   end
   ```

   `add2(5, 3)` gives `8` and `subtract2(5, 3)` gives `2`. On the first pass, the code that is built is `add2(a, b) = a + b`: `$op(a, b)` with `op = :+` is the call `+(a, b)`, which Julia writes as `a + b`.
8. Without `esc`, `@macroexpand @set_zero z` gives something like `:(var"#1#z" = 0)`, with a name that Julia has invented, and afterward `z` gives ``UndefVarError: `z` not defined in `Main` ``: the macro has created another variable. With `esc`, it gives `:(z = 0)`, and `z` is `0`. Hygiene protects the variables of whoever uses the macro; `esc` says when the macro wants to touch them on purpose. The lab doesn't imitate the change of name and sends you to the cloud.
::::
