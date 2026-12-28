---
title: "Project 2 · A differentiator for the classroom"
subtitle: A package that differentiates as we do in class, rule by rule, and checks whether a student got the derivative right
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In class, differentiating means applying rules: the derivative of a sum is the sum of the derivatives, the derivative of a product follows the product rule, the one for `sin(x²)` needs the chain rule. They are mechanical rules, and that is why a program can apply them. Since chapter 20 we know that, for Julia, an expression like `:(x^2 + 3x + 1)` isn't a string but a tree (an `Expr`), with a head and some arguments that a program can go through and build. And since chapter 18 we know that a function can have a different method for each type.

In this project we put the two things together and build, from scratch, a small **package** that differentiates. And we give it a use in the classroom: checking whether the derivative a student has written is correct, however it is written.

## The question

How does a program differentiate? How does it turn the rules on the board into code? And once it knows how to differentiate, how does it decide whether `cos(2x) * 2` and `2 * cos(2x)`, which are different trees, are the same derivative?

## The plan

This time the project is a Julia **package** (chapter 23), created with `Pkg.generate`:

```text
Derivatives/
├─ Project.toml          the name, the identifier, the version and the dependencies
├─ src/
│  └─ Derivatives.jl     the module: differentiate, simplify, evaluate, check
├─ test/
│  └─ runtests.jl        the tests, written before the code
└─ notebook.jl           a Pluto notebook to use in class
```

It moves forward in five steps: the **two easy cases**, a number and a variable, with two methods (chapters 18 and 20); the **rules** for the sum, the product and the power, which build new trees; **simplifying** the result; the **chain rule**, with `sin`, `cos`, `exp` and `log`; and **checking** a student's answer by calculating instead of comparing trees. The “In depth” section has the real package, with the tests written first.

:::{important} One method for each type of node
The tree of an expression has three types of pieces: numbers (`3`), symbols (`:x`) and expressions (`:(3x)`), which contain pieces themselves. `differentiate` has a method for each type, and the one for expressions calls itself with its pieces. It is the recursion from chapter 5 and the multiple dispatch from chapter 18, working together on the tree from chapter 20.
:::

You can download the whole package: [Derivatives.zip](https://julia.antonychanes.com/en/datos/proyectos/Derivatives.zip).

## Building it

### 1 · The two easy cases

`:(x^2 + 3x + 1)` is an `Expr` whose first argument is the operation, `:+`, and the others are the three terms: `:(x ^ 2)` and `:(3x)`, which are expressions themselves, and the number `1`. The leaves of the tree are numbers or symbols, and their derivatives are the easiest ones: the derivative of a number is 0, and the derivative of a symbol is 1 if it is the variable and 0 if it is another letter.

:::{tip} Predict
What will `differentiate(7, :x)`, `differentiate(:x, :x)` and `differentiate(:y, :x)` return? Which method does Julia choose in each case?
:::

```{code-cell} julia
ex = :(x^2 + 3x + 1)
ex.args
differentiate(c::Number, x) = 0
differentiate(s::Symbol, x) = s == x ? 1 : 0
differentiate(7, :x)
differentiate(:x, :x)
differentiate(:y, :x)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/27-derivative-project-1.json","config":{"etiqueta":"two methods","idea":"ex is a tree: the head :call, the operation :+ and three terms. differentiate has one method for numbers and another for symbols, and Julia chooses one or the other according to the type of what it receives.","titulo":"The leaves of the tree"}}
```

`ex.args` is a `Vector{Any}` with four pieces: the symbol `:+`, two expressions and a number. `differentiate(7, :x)` uses the method for numbers and gives 0; `differentiate(:x, :x)` uses the one for symbols and gives 1; `differentiate(:y, :x)`, also the one for symbols, gives 0, because when you differentiate with respect to `x`, `y` is a constant.

The third type is missing: expressions. That is where all the work is.

### 2 · The rules

To differentiate an expression, `differentiate` looks at its operation, `ex.args[1]`, and applies the right rule. Each rule **builds a new expression** with `:( … )` and `$` (chapter 20), and calls `differentiate` with the pieces:

- **Sum**: the derivative of `a + b + c` is `a' + b' + c'`.
- **Product**: the derivative of `a * b` is `a' * b + a * b'`.
- **Power** with a fixed exponent: the derivative of `a ^ n` is `n * a ^ (n - 1) * a'`. That last `a'` is the chain rule: if `a` is just `x`, it is 1.

:::{tip} Predict
What will `differentiate(:(x^2 + 3x + 1), :x)` return? Will it be `2x + 3`, just like that? And what will happen with `sin(x)`?
:::

```{code-cell} julia
differentiate(c::Number, x) = 0
differentiate(s::Symbol, x) = s == x ? 1 : 0
function differentiate(ex::Expr, x)
    op = ex.args[1]
    a = ex.args[2]
    if op == :+
        r = differentiate(a, x)
        for b in ex.args[3:end]
            r = :($r + $(differentiate(b, x)))
        end
        return r
    elseif op == :*
        b = ex.args[3]
        return :($(differentiate(a, x)) * $b + $a * $(differentiate(b, x)))
    elseif op == :^
        n = ex.args[3]
        return :($n * $a ^ ($n - 1) * $(differentiate(a, x)))
    end
    error("can't differentiate $op")
end
d = differentiate(:(x^2 + 3x + 1), :x)
differentiate(:(sin(x)), :x)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/27-derivative-project-2.json","config":{"etiqueta":"recursion","idea":"For the sum, differentiate calls itself with each term: the power, the product and the number. Each rule builds a new tree with $. The result is correct, but it is full of ones and zeros. And there is no rule for sin: error.","titulo":"Rule by rule"}}
```

The result is `(2 * x ^ (2 - 1) * 1 + (0 * x + 3 * 1)) + 0`. It is **correct**: if you simplify it by hand, it gives `2x + 3`. But the program has applied the rules to the letter, without thinking: the derivative of the `x` inside the power (the `* 1`), that of the 3 in `3x` (the `0 * x`), that of the final 1 (the `+ 0`). It is what a student who applies the rules without looking at the result would do.

And `sin(x)` gives the error we wrote, `can't differentiate sin`: the program only knows the rules we have taught it. Both things are fixed in sections 3 and 4.

### 3 · Simplifying

`simplify` goes through the tree from the leaves up, like `differentiate`, and at each node it removes what isn't needed:

- if all the arguments are numbers, it does the calculation with `eval` (chapter 20): `2 - 1` is `1`, and `3 * 1` is `3`;
- in a sum, it removes the zeros; in a product, if there is a zero, everything is zero, and if not, it removes the ones;
- `a ^ 1` is `a`;
- a sum or a product that is left with a single argument is that argument.

:::{tip} Predict
Applied to the derivative from section 2, will `simplify` give exactly `2x + 3`? In what order will the ones and the zeros disappear?
:::

```{code-cell} julia
simplify(e) = e
function simplify(ex::Expr)
    op = ex.args[1]
    args = [simplify(a) for a in ex.args[2:end]]
    if all(a -> a isa Number, args)
        return eval(Expr(:call, op, args...))
    end
    if op == :+
        args = filter(a -> a != 0, args)
    elseif op == :*
        if any(a -> a == 0, args)
            return 0
        end
        args = filter(a -> a != 1, args)
    elseif op == :^ && args[2] == 1
        return args[1]
    end
    if (op == :+ || op == :*) && length(args) == 1
        return args[1]
    end
    return Expr(:call, op, args...)
end
d = :((2 * x ^ (2 - 1) * 1 + (0 * x + 3 * 1)) + 0)
simplify(d)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/27-derivative-project-3.json","config":{"etiqueta":"simplifying","idea":"simplify first goes down to the leaves, which stay as they are, and on the way back up it cleans each node: 2 - 1 is calculated, x ^ 1 becomes x, 0 * x becomes 0, the ones and the zeros disappear. At the end, 2x + 3 is left.","titulo":"From the leaves to the root"}}
```

You get `2x + 3`. Julia writes `2x` and not `2 * x` because that is how it writes a product of a number and a symbol (chapter 20). `simplify(e) = e` is the method for everything that isn't an expression: numbers and symbols are already simplified.

`simplify` knows little algebra. It doesn't know that `x + x` is `2x`, or that `(1 / x) * x` is 1: it leaves the derivative of `2 * x * x` as `2 * (x + x)`. Simplifying completely is very hard, and computer algebra programs have been working on it for decades. This is enough for our purpose, because in section 5 we won't compare trees.

### 4 · The chain rule

For functions, the rule is always the same: the derivative of `f(a)` is `f'(a) · a'`. Only `f'` changes:

- `sin(a)` → `cos(a) * a'`
- `cos(a)` → `-(sin(a)) * a'`
- `exp(a)` → `exp(a) * a'`
- `log(a)` → `a' / a`

The factor `a'` is the call to `differentiate` with what is inside. That is the chain rule, and it is recursion that applies it at any depth: `sin(exp(x^2))` works without writing anything else.

:::{tip} Predict
What will the derivatives of `sin(x^2)` and of `exp(3x)` give, once simplified? Where will the `2x` appear, and where the 3?
:::

```{code-cell} julia
differentiate(c::Number, x) = 0
differentiate(s::Symbol, x) = s == x ? 1 : 0
function differentiate(ex::Expr, x)
    op = ex.args[1]
    a = ex.args[2]
    if op == :*
        b = ex.args[3]
        return :($(differentiate(a, x)) * $b + $a * $(differentiate(b, x)))
    elseif op == :^
        n = ex.args[3]
        return :($n * $a ^ ($n - 1) * $(differentiate(a, x)))
    elseif op == :sin
        return :(cos($a) * $(differentiate(a, x)))
    elseif op == :cos
        return :(-(sin($a)) * $(differentiate(a, x)))
    elseif op == :exp
        return :(exp($a) * $(differentiate(a, x)))
    elseif op == :log
        return :($(differentiate(a, x)) / $a)
    end
    error("can't differentiate $op")
end
simplify(e) = e
function simplify(ex::Expr)
    op = ex.args[1]
    args = [simplify(a) for a in ex.args[2:end]]
    if all(a -> a isa Number, args)
        return eval(Expr(:call, op, args...))
    end
    if op == :*
        if any(a -> a == 0, args)
            return 0
        end
        args = filter(a -> a != 1, args)
    elseif op == :^ && args[2] == 1
        return args[1]
    end
    if op == :* && length(args) == 1
        return args[1]
    end
    return Expr(:call, op, args...)
end
d = differentiate(:(sin(x^2)), :x)
simplify(d)
simplify(differentiate(:(exp(3x)), :x))
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/27-derivative-project-4.json","config":{"etiqueta":"chain rule","idea":"For sin(x ^ 2), differentiate writes cos(x ^ 2) and multiplies by the derivative of what is inside, which needs another call: the one for the power. Then simplify cleans up the result: cos(x ^ 2) * (2x).","titulo":"From the outside in"}}
```

The derivative of `sin(x^2)` is `cos(x ^ 2) * (2 * x ^ (2 - 1) * 1)`, and simplified, `cos(x ^ 2) * (2x)`. The derivative of `exp(3x)` is `exp(3x) * 3`. It is the same as you would get in class, written in another order: `2x · cos(x²)` and `3e^(3x)`.

In the package, `differentiate` puts all the rules together in a single method for `Expr`, and adds subtraction, division and the product of more than two factors. What it doesn't know, such as `tan`, still gives the error `can't differentiate tan`, and there is a test that checks it.

### 5 · Checking a student

A student differentiates `sin(2x)` and writes `2 * cos(2x)`. Our program would give `cos(2x) * 2`. Is it right? As trees they are different, and `==` compares trees. And simplifying more doesn't help: there are infinitely many correct ways of writing a derivative. The idea is a different one: **calculating**. If two expressions have the same value at several points, they are almost certainly the same function. `evaluate` calculates the value of an expression for a given `x`, going through the tree like `differentiate`, and `check` compares at three points, 0.5, 1.5 and 2.5, with `≈` (chapter 22).

:::{tip} Predict
What will `:(2 * cos(2x)) == :(cos(2x) * 2)` give? And what will `check` say about `2 * cos(2x)` and about `cos(2x)` as derivatives of `sin(2x)`?
:::

```{code-cell} julia
differentiate(c::Number, x) = 0
differentiate(s::Symbol, x) = s == x ? 1 : 0
function differentiate(ex::Expr, x)
    op = ex.args[1]
    a = ex.args[2]
    if op == :*
        b = ex.args[3]
        return :($(differentiate(a, x)) * $b + $a * $(differentiate(b, x)))
    elseif op == :sin
        return :(cos($a) * $(differentiate(a, x)))
    end
    error("can't differentiate $op")
end
evaluate(c::Number, x, v) = c
evaluate(s::Symbol, x, v) = s == x ? v : error("don't know the value of $s")
function evaluate(ex::Expr, x, v)
    op = ex.args[1]
    a = [evaluate(b, x, v) for b in ex.args[2:end]]
    if op == :+
        return sum(a)
    elseif op == :*
        return prod(a)
    elseif op == :sin
        return sin(a[1])
    elseif op == :cos
        return cos(a[1])
    end
    error("can't evaluate $op")
end
function check(answer, ex, x)
    d = differentiate(ex, x)
    for v in [0.5, 1.5, 2.5]
        if !(evaluate(answer, x, v) ≈ evaluate(d, x, v))
            return false
        end
    end
    return true
end
:(2 * cos(2x)) == :(cos(2x) * 2)
check(:(2 * cos(2x)), :(sin(2x)), :x)
check(:(cos(2x)), :(sin(2x)), :x)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/27-derivative-project-5.json","config":{"etiqueta":"checking","idea":"The two trees are different, and == says so. check calculates the student's answer and the derivative at three points: 2 * cos(2x) matches at all three; cos(2x), which is missing the 2 from the chain rule, fails at the first one.","titulo":"Calculating instead of comparing"}}
```

`==` says `false`: the trees are different. But `check` accepts `2 * cos(2x)`, because it has the same value as the derivative at all three points. And it rejects `cos(2x)` as soon as it calculates the first one: for `x = 0.5`, the answer is `cos(1) ≈ 0.54` and the derivative is `2 cos(1) ≈ 1.08`. It is the most typical mistake with the chain rule: forgetting the derivative of what is inside.

Checking at a few points isn't a proof. A wrong answer that happened to match the right one at exactly 0.5, 1.5 and 2.5 would pass. We will see that in exercise 8, and why in practice random points are used.

To use it in class, the package's Pluto notebook has two text boxes, the function and the student's derivative, and it says whether it is correct without showing the answer, which you can see by checking a box. Its cells:

```julia
begin
    using PlutoUI
    include(joinpath(@__DIR__, "src", "Derivatives.jl"))
    using .Derivatives
end

md"""Function: $(@bind func TextField(default = "sin(2x)"))"""

md"""Your derivative: $(@bind answer TextField(default = "cos(2x)"))"""

ex = Meta.parse(func)

if check(Meta.parse(answer), ex, :x)
    md"✓ **Correct.**"
else
    md"✗ **Not yet.** Check the chain rule and the signs."
end

md"""
Do you want to see the answer? $(@bind reveal CheckBox())
"""

reveal ? simplify(differentiate(ex, :x)) : md""
```

`Meta.parse` (chapter 20) converts what the student types, a string, into the expression that `check` needs. Every time a box changes, Pluto recalculates only the cells that depend on it (chapter 24).

::::{div}
:class: afondo
### 6 · The package, in depth

**Creating the package.** `Pkg.generate("Derivatives")` creates the folder with two files: a `Project.toml` with the name, a unique identifier (`uuid`), the version `0.1.0` and the author, and a `src/Derivatives.jl` with a sample module (in Julia 1.13, with two functions, `hello` and `domath`). We replace the sample with our module and add `Test` as a dependency only for the tests:

```toml
name = "Derivatives"
uuid = "186c038b-7902-4af9-8ba5-3f579403d935"
version = "0.1.0"
authors = ["Antonio Chanes Espigares"]

[compat]
julia = "1.13"

[extras]
Test = "8dfed614-e22c-5e08-85e1-65c5234f0b40"

[targets]
test = ["Test"]
```

**The tests, first.** Before writing `differentiate`, we write what it has to do, in `test/runtests.jl`, with three `@testset`s: `differentiate` (six tests, among them `simplify(differentiate(:(x^2 + 3x + 1), :x)) == :(2x + 3)` and `@test_throws ErrorException differentiate(:(tan(x)), :x)`), `simplify` (four) and `check` (five, two of them with answers that have to fail). With the sample module, `Pkg.test()` fails, as it should:

```text
Test Summary: | Fail  Error  Total  Time
differentiate |    1      5      6  2.5s
ERROR: Package Derivatives errored during testing
```

Five errors, because `differentiate` and `simplify` don't exist (`UndefVarError`), and one failure, because `@test_throws` expected an `ErrorException` and got a different error. The first version of the module passed five of the six tests in `differentiate`, and the sixth found a real bug: `simplify(differentiate(:(sin(x^2)), :x))` gave `x ^ 2 * (2x)`. It had lost the `cos`. The rule “an operation with a single argument is that argument” was meant for a sum or a product left with no companions, but it was also being applied to `cos(x ^ 2)`, which always has a single argument. With the rule fixed, with `(op == :+ || op == :*)`:

```text
Test Summary: | Pass  Total  Time
differentiate |    6      6  0.5s
Test Summary: | Pass  Total  Time
simplify      |    4      4  0.0s
Test Summary: | Pass  Total  Time
check         |    5      5  0.5s
     Testing Derivatives tests passed
```

Without the test, that bug would have reached the classroom.

**Using it.** From the package's folder, `julia --project=.` and `using Derivatives` load it. From another project, `Pkg.develop(path = "path/to/Derivatives")` adds it as a dependency without publishing it. For anybody to be able to write `Pkg.add("Derivatives")`, you would have to upload it to GitHub and register it in the General registry (chapter 23), which asks, among other things, that the name can't be confused with another package.

**The real packages.** Symbolics.jl differentiates expressions with `expand_derivatives(Differential(x)(sin(x^2)))` and knows much more algebra than `simplify`. And to differentiate numerically, without trees, ForwardDiff (chapter 14) uses **dual numbers**: a number that carries its value and its derivative at the same time, and a method of `+`, `*`, `sin`… for them. Multiple dispatch again: the same code for the function, with another type of number, calculates the derivative.

**What it doesn't do.** `simplify` doesn't combine terms (`x + x`), doesn't factor out common terms and doesn't know that `(1 / x) * x` is 1. `differentiate` has no rule for `tan`, and for `x ^ x`, where the exponent depends on `x` too, it gives a wrong answer without any warning. And `evaluate` can't calculate expressions with other letters, such as `a * x`. Each of these is an exercise.
::::

:::{admonition} The same idea in three languages
:class: seealso

Differentiating `sin(x²)`, `x² + 3x + 1` and `x + x`, checked in all three languages:

| | Julia (Symbolics 7.49) | Python (SymPy 1.14) | R (`D`, built in) |
|---|---|---|---|
| How | `expand_derivatives(Differential(x)(sin(x^2)))` | `diff(sin(x**2), x)` | `D(quote(sin(x^2)), "x")` |
| `sin(x²)` | `2cos(x^2)*x` | `2*x*cos(x**2)` | `cos(x^2) * (2 * x)` |
| `x² + 3x + 1` | `3 + 2x` | `2*x + 3` | `2 * x + 3` |
| `x + x` | `2` | `2` | `1 + 1` |

R comes with a symbolic differentiator, `D`, which works with the tree of an expression, like ours, and doesn't combine terms either: for the derivative of `x + x` it gives `1 + 1`. SymPy and Symbolics simplify as they build: `x + x` is already `2*x` (or `2x`) before differentiating. What we have written is more like `D` than like SymPy, and the interesting thing is that it fits in about a hundred lines because Julia stores its own code as trees that a program can go through.
:::

## Connections

- **Expressions** (chapter 20): `differentiate` receives and builds `Expr`s with `:( … )` and `$`, and `simplify` does calculations with `eval`.
- **Multiple dispatch** (chapter 18): one method per type of node, `Number`, `Symbol` and `Expr`, for `differentiate` and `evaluate`; `simplify` needs only two, one for `Expr` and one for everything else.
- **Functions and recursion** (chapter 5): the three functions call themselves with the pieces of the tree.
- **Errors and tests** (chapter 22): `error("can't differentiate …")`, the tests written first and the test that found the bug with the `cos`.
- **Packages and notebooks** (chapters 23 and 24): a package with its `Project.toml` and its tests, and a notebook for the classroom.
- **Equations and optimization** (chapter 14): Newton needed the derivative; now we can calculate it, and not only check it.

## And now

With these two projects, the book ends. We have gone from `1 + 1` to an epidemiological model fitted to real data and a program that differentiates, by way of everything in between. And at each step, with the viewer, we have looked at what Julia does inside.

From here on, the path is yours. You can improve the two projects with the exercises and with what we left out, or start one of your own: some data that interests you, a model you want to understand, a tool that saves you work. To write and run your own programs, the [lab](lab.md) is still open, with its interpreter in the browser, the link to the cloud and the instructions for installing Julia on your computer.

## Exercises

1. **By hand and by machine.** Differentiate `x^3`, `x * sin(x)` and `(x + 1)^2` by hand. Then run them through the package's `differentiate` and `simplify` and compare. Do they match? Are they written the same way?
2. **What it doesn't simplify.** What does `simplify(differentiate(:(2 * x * x), :x))` give? Is it correct? What would `simplify` need to get to `4x`?
3. **The derivative of x − x.** `differentiate(:(x - x), :x)` gives `1 - 1`, and `simplify` turns it into 0. But `simplify(:(x - x))` leaves `x - x`. Why one and not the other?
4. **A new rule.** Add the rule for the square root to `differentiate`: the derivative of `sqrt(a)` is `a' / (2 * sqrt(a))`. And add the calculation of `sqrt` to `evaluate`. Check that `check(:(1 / (2 * sqrt(x))), :(sqrt(x)), :x)` gives `true`.
5. **Grade a student's work.** One student says that the derivative of `exp(x^2)` is `exp(x^2)`, and another, that it is `2x * exp(x^2)`. Check both answers with `check`.
6. **One more test.** Write a test that checks that the derivative of `log(x)` is `1 / x`, first comparing trees with `==` and then with `check`. Which one passes? Why?

::::{div}
:class: afondo
7. **The product of more than two.** In the package, `differentiate` treats `a * b * c` as `a * (b * c)`. Differentiate `:(2 * x * x)` step by step, as the program does, and check that you get the same as in exercise 2.
8. **Fooling check.** The answer `2x + 3 + sin(2π · x)` isn't the derivative of `x^2 + 3x + 1`. Write it with `3.141592653589793` instead of π and run it through `check`. What happens, and why? How would you fix it?
::::

## Answers

1. By hand: `3x²`, `sin(x) + x·cos(x)` and `2(x + 1)`. The package gives `3 * x ^ 2`, `sin(x) + x * cos(x)` and `2 * (x + 1)`: the same, written the way Julia writes it.
2. `2 * (x + x)`. It is correct, because `2(x + x) = 4x`, but `simplify` can't combine equal terms: it would have to recognize that the two terms are the same tree and turn them into `2 * x`, and then multiply the numbers.
3. `1 - 1` only has numbers, and `simplify` does the calculations for the nodes whose arguments are all numbers, with `eval`. `x - x` has symbols, and `simplify` doesn't know that subtracting two equal symbols gives 0: it doesn't have that rule.
4. In `differentiate`, `elseif op == :sqrt` and `return :($(differentiate(a, x)) / (2 * sqrt($a)))`; in `evaluate`, `elseif op == :sqrt` and `return sqrt(a[1])`. `check` gives `true`, because the answer has the same value as the derivative at all three points.
5. `check(:(exp(x^2)), :(exp(x^2)), :x)` gives `false`: the derivative of what is inside is missing. `check(:(2x * exp(x^2)), :(exp(x^2)), :x)` gives `true`.
6. `@test simplify(differentiate(:(log(x)), :x)) == :(1 / x)` passes, because the rule writes exactly `1 / x`. With `@test check(:(1 / x), :(log(x)), :x)` it passes too. But if the student wrote `x ^ -1`, only the second one would pass: the test with `==` depends on how the tree is written, and the one with `check`, on its value.

::::{div}
:class: afondo
7. `differentiate(2 * (x * x)) = 0 * (x * x) + 2 * differentiate(x * x)`, and `differentiate(x * x) = 1x + x * 1`. All together, `0 * (x * x) + 2 * (1x + x * 1)`, and simplified, `2 * (x + x)`, as in exercise 2.
8. `check` gives `true`. At 0.5, 1.5 and 2.5, `sin(2π · x)` is practically 0 (sine of π, 3π and 5π), so the wrong answer matches the right one at exactly the three points it looks at. You fix it by checking at random points, with `rand()`, which change every time: it is almost impossible for a wrong answer to be right at points it doesn't know in advance. Automatic grading programs do that, with more points.
::::
