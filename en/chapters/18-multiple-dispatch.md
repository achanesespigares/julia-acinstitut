---
title: Multiple dispatch
subtitle: Julia chooses what to do by looking at the types of all the arguments at once
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *The type system* you saw that a function can have several methods, `what_is(x::Integer)`, `what_is(x::AbstractFloat)`…, and that on each call Julia chooses the most specific one that fits the type of the argument. And in *Your own types* you defined `area(c::Circle)` and `area(r::Rectangle)`. Always with a single argument.

## The question

How does Julia choose when there are two arguments, or three? Why do `1 + 2.5` and `2.5 + 1` both work? What happens if two methods fit equally well? And can I teach `+` to add things that aren't numbers?

## The idea

Julia chooses the method by looking at the types of **all** the arguments at once. This is **multiple dispatch**: one method for an integer and a decimal, another for a decimal and an integer, another for two points… The most specific one wins, the one that fits with the lowest types in the tree in every position.

If none is more specific than all the others, Julia doesn't pick one at random: it gives an **ambiguity** error and says which method is missing. And since operators such as `+`, `*` or `==` are functions with methods, you can add methods to them for your own types. From then on, all the code that uses `+`, including code that already existed, knows how to work with them.

:::{important} A function is a family of methods
`+` isn't a piece of code: it is a name with hundreds of methods, one for each combination of types. Julia chooses among them by looking at all the arguments, and you can add your own. That is why a function written once, like `total` in section 5, works for integers, fractions and points without changing anything.
:::

## Building it

### 1 · Looking at both arguments

:::{tip} Predict
There is a method for two integers, one for an integer and a decimal, another for a decimal and an integer, and one for anything at all. What will `pair_up(2.5, 3.5)` say, with two decimals?
:::

```{code-cell} julia
pair_up(x::Integer, y::Integer) = "two integers"
pair_up(x::Integer, y::AbstractFloat) = "an integer and a decimal"
pair_up(x::AbstractFloat, y::Integer) = "a decimal and an integer"
pair_up(x, y) = "something else"
pair_up(1, 2)
pair_up(1, 2.5)
pair_up(2.5, 1)
pair_up(2.5, 3.5)
pair_up(1, "two")
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/18-multiple-dispatch-1.json","config":{"etiqueta":"two arguments","idea":"With several arguments, Julia looks at the type of each one and chooses the method that fits in every position with the most specific types. The order matters: an integer and a decimal is not the same as a decimal and an integer.","titulo":"A method for each pair of types"}}
```

The four lines create one function, `pair_up`, with four methods, and each one gives a type to **each** argument. On each call, Julia looks at both: `pair_up(1, 2.5)` is an `Int64` and a `Float64`, and the only method that fits that pair, apart from the general one, is `pair_up(x::Integer, y::AbstractFloat)`. `pair_up(2.5, 1)` has the same types the other way around, and goes to another method. The order of the arguments counts.

`pair_up(2.5, 3.5)` is two decimals, and there is no method for two `AbstractFloat` values: the only one that fits is `pair_up(x, y)`, which has no types and accepts anything, and it says “something else”. The same goes for `pair_up(1, "two")`, because a string is neither an integer nor a decimal.

Whenever several fit, the most specific one wins. With `pair_up(1, 2)`, both `pair_up(x::Integer, y::Integer)` and `pair_up(x, y)` fit, and the first one wins, because `Integer` is below `Any` in both positions. On each call, the viewer tells you which method Julia has chosen.

### 2 · Rock, paper, scissors

:::{tip} Predict
Only three methods say `true`. Of the nine possible pairs, how many times will `beats` say yes?
:::

```{code-cell} julia
abstract type Move end
struct Rock <: Move end
struct Paper <: Move end
struct Scissors <: Move end
beats(a::Move, b::Move) = false
beats(a::Rock, b::Scissors) = true
beats(a::Scissors, b::Paper) = true
beats(a::Paper, b::Rock) = true
moves = [Rock(), Paper(), Scissors()]
for a in moves, b in moves
    w = beats(a, b)
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/18-multiple-dispatch-2.json","config":{"columnas":["a","b","w"],"etiqueta":"dispatch by pairs","fila_en":"fin_iteracion","idea":"Each move is a type, and the rules of the game are methods of beats for each pair of types. The general method says false; the three that say true are more specific and win when they fit.","titulo":"The rules of the game, as methods"}}
```

`Move` is an abstract type, and `Rock`, `Paper` and `Scissors` are concrete types with no fields: they don't store anything, because the only thing that matters about them is **what type they are**. `Rock()` creates a rock.

The rules of the game aren't in any `if`. They are in the methods: a general one, `beats(a::Move, b::Move)`, which says `false`, and three more specific ones for the three pairs in which the first move wins. On each pass, Julia looks at the types of `a` and `b` and chooses. With a rock and scissors, two methods fit, the general one and `beats(a::Rock, b::Scissors)`, and the second one wins, because it is more specific in both positions. With two rocks, only the general one fits.

The `for` with two variables, `for a in moves, b in moves`, is a loop inside another one written on a single line: for each `a`, it goes through all the `b`s. The table shows the nine pairs: `beats` says yes three times, once for each rule. Without multiple dispatch you would have to write something like `if a isa Rock && b isa Scissors … elseif …`, with all the combinations together. With it, each rule is a separate method, and adding a new move means adding methods, without touching the ones that are already there.

### 3 · Two methods that fit equally well

:::{tip} Predict
One method wants the integer first and the other wants it second. With `mix(1, 2)`, both arguments are integers: which one will Julia choose?
:::

```{code-cell} julia
mix(x::Integer, y::Number) = "the integer goes first"
mix(x::Number, y::Integer) = "the integer goes second"
mix(1, 2.5)
mix(2.5, 1)
mix(1, 2)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/18-multiple-dispatch-3.json","config":{"etiqueta":"ambiguity","idea":"If two methods fit and neither is more specific than the other in every position, Julia doesn't choose: it gives an ambiguity error and says which method you would have to add.","titulo":"When no method wins"}}
```

With `mix(1, 2.5)` only the first method fits, because `2.5` isn't an `Integer`; with `mix(2.5, 1)`, only the second. But `mix(1, 2)` is two integers, and both fit. Which one is more specific? The first one is, in the first argument (`Integer` compared with `Number`), and the second one is, in the second. Neither wins in every position.

Julia doesn't toss a coin: it gives a **`MethodError`** that says that the call `mix(::Int64, ::Int64)` is **ambiguous**, shows the two candidates and suggests the fix: `Possible fix, define mix(::Integer, ::Integer)`. A method for two integers would be more specific than both at once, and it would break the tie. That is exercise 1.

Julia's refusal to choose is an advantage: a program that did one thing or another depending on the order in which the methods were defined would be very hard to understand.

### 4 · Teaching `+` to add points

:::{tip} Predict
There is a method of `*` for a number times a point. Will `p * 2` work, with the point first?
:::

```{code-cell} julia
struct Point{T<:Real}
    x::T
    y::T
end
Base.:+(a::Point, b::Point) = Point(a.x + b.x, a.y + b.y)
Base.:*(k::Real, a::Point) = Point(k * a.x, k * a.y)
p = Point(1, 2)
q = Point(3, 4)
p + q
2 * p
p + 0.5 * q
p * 2
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/18-multiple-dispatch-4.json","config":{"etiqueta":"Base.:+ · Base.:*","idea":"Operators are functions of Julia, from the Base module. Base.:+(a::Point, b::Point) adds a method to them for your points. Since dispatch looks at all the arguments, a number times a point and a point times a number are different methods.","titulo":"A new method for an operator"}}
```

`p + q` is another way of writing `+(p, q)`: a call to the function `+` with two arguments. `+` is one of Julia's functions, from the `Base` module, and it already has a great many methods (`length(methods(+))` gives 190 in a freshly opened REPL): one for two integers, another for two fractions, another for two numbers of different types… None for points.

`Base.:+(a::Point, b::Point) = …` **adds a method to it**. You write it like that, with `Base.` in front, to say that it isn't a new function of yours that happens to be called `+`, but one more method for Julia's `+`. From that moment on, `p + q` works and gives `Point{Int64}(4, 6)`. Inside the method, `a.x + b.x` uses `+` again, this time with two integers, and Julia chooses the method for integers: dispatch is at work in every `+`.

The method of `*` is for a `Real` and a `Point`, in that order. `2 * p` gives `Point{Int64}(2, 4)`. `p + 0.5 * q` combines the two: `0.5 * q` is `Point{Float64}(1.5, 2.0)`, and adding `p` to it gives `Point{Float64}(2.5, 4.0)`, because `1 + 1.5` already knows that it has to give a decimal. But `p * 2` gives a `MethodError`: `no method matching *(::Point{Int64}, ::Int64)`. To Julia, a point times a number is another pair of types, and nobody has told it what to do with it. You will fix it in exercise 5.

### 5 · Written once, works for everything

:::{tip} Predict
`total` knows nothing about points: it only uses `+`. Will it work with a vector of points? And `sum`, which is Julia's?
:::

```{code-cell} julia
struct Point{T<:Real}
    x::T
    y::T
end
Base.:+(a::Point, b::Point) = Point(a.x + b.x, a.y + b.y)
function total(v)
    s = v[1]
    for x in v[2:end]
        s = s + x
    end
    return s
end
total([1, 2, 3])
total([1//2, 1//3])
points = [Point(1, 2), Point(3, 4), Point(5, 6)]
total(points)
sum(points)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/18-multiple-dispatch-5.json","config":{"etiqueta":"generic code","idea":"total only uses +, without saying what type the elements are. Each s + x chooses its method on the spot: the one for integers, the one for fractions or the one for points. Even sum, which is Julia's, adds points without changing anything.","titulo":"One function, many types"}}
```

`total(v)` doesn't give any type: it adds up the elements of `v` one by one with `+`. With `[1, 2, 3]` it gives `6`; with two fractions, `5//6`. And with a vector of points, `Point{Int64}(9, 12)`. On each `s = s + x`, Julia looks at the types of `s` and `x` and chooses the method of `+`: the one for integers, the one for fractions or yours. That is why the viewer goes into your method of `+` on the passes with points.

The most striking part is the last line. `sum` is one of Julia's functions, written long before your `Point` existed, and it works too: internally it does the same as `total`, adding with `+`. You have added a method to `+`, and all the code that adds, yours and Julia's, knows how to add points. That is how Julia packages **combine**: one defines a type, another writes generic functions, and they work together without knowing each other.

::::{div}
:class: afondo
### 6 · How Julia chooses, and what it does with its choice

**More specific means a subtype.** Julia stores the signature of each method as a tuple of types: `pair_up(x::Integer, y::AbstractFloat)` is `Tuple{Integer, AbstractFloat}`. A call `pair_up(1, 2.5)` is `Tuple{Int64, Float64}`, and a method fits if the tuple of the call is a subtype of its own: `Tuple{Int64, Float64} <: Tuple{Integer, AbstractFloat}` is `true`. Among the ones that fit, one method is more specific than another if its tuple is a subtype of the other's; `Tuple{Integer, AbstractFloat} <: Tuple{Any, Any}`, so it beats `pair_up(x, y)`. With `mix`, `Tuple{Integer, Number}` isn't a subtype of `Tuple{Number, Integer}`, nor the other way around: that is why it is an ambiguity.

**Seeing what there is.** `methods(pair_up)` lists the four methods, each with the file and the line where it is defined. And `@which pair_up(1, 2.5)` says which one Julia would choose for that call, without running it: `pair_up(x::Integer, y::AbstractFloat)`. In the REPL it is always at hand; in a file you have to write `using InteractiveUtils` first.

**`where`: the same type in both.** Sometimes it doesn't matter what the type is, only that both arguments are of the same one. `same_type(x::T, y::T) where {T} = "both are $T"` has a parameter, `T`, which Julia works out from the arguments: `same_type(1, 2)` gives `"both are Int64"`, `same_type("a", "b")` gives `"both are String"`, and with `same_type(1, 2.0)` there is no `T` that is both `Int64` and `Float64`, so the method doesn't fit. With a bound, `where {T<:Real}`, `T` also has to be a real number. It is the same as the parameters of `Point{T}`, but in a method. You will try it in exercises 7 and 8.

**One compiled version for each combination.** Dispatch doesn't slow Julia down. The first time you call `total` with a `Vector{Int64}`, Julia compiles a version of `total` just for that type, in which each `s + x` already knows that it is an addition of integers and doesn't have to choose anything. After section 5, `Base.specializations` counts three compiled versions of `total`: for `Vector{Int64}`, for `Vector{Rational{Int64}}` and for `Vector{Point{Int64}}`. Choosing the method only costs something when Julia can't know the types in advance, as in a `Vector{Real}` (that “18 times longer” from *The type system*). It is the subject of *Performance*.

**Type piracy.** You can add methods to `+` for your own types, but it isn't a good idea to do it for types that aren't yours. The Julia manual calls it *type piracy*: extending or redefining methods of `Base` or of other packages for types that you haven't defined. If a program added `Base.:+(a::String, b::String) = a * b`, it would change what `+` does in any other code that runs alongside it, packages included. Add methods when at least one of the types is yours, like `Point`.

**And in the lab.** The five programs work in the lab, with the same choices as Julia: the lab compares the signatures as subtypes, gives the same ambiguity message and lets you add methods to the operators in `Base` for your types (`Base.:+`, `Base.:-`, `Base.:*`, `Base.:(==)`…). It also understands `where`. When there is something it can't do, such as `methods`, `@which` or adding methods to `+` for Julia's own types, it tells you so and sends you to the cloud.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| A method according to the types | multiple dispatch: all the arguments | one method per class, or `functools.singledispatch`: only the first argument | S3: the first argument; S4 (`setMethod` with `signature("integer", "numeric")`): all of them |
| Add two points | `Base.:+(a::Point, b::Point)` | `def __add__(self, other)` in the class | `setMethod("+", signature("Point", "Point"))` in S4 |
| A number times a point, and the other way around | two methods of `*`: `(::Real, ::Point)` and `(::Point, ::Real)` | `__rmul__` and `__mul__` | two methods with the two signatures |
| Two methods that fit equally well | error: `is ambiguous`, with the fix | almost never, because it only looks at the first; if the value fits two unrelated abstract classes, `RuntimeError: Ambiguous dispatch` | S4 picks one and tells you with a note |

In Python, `p * 2` without `__mul__` gives `TypeError: unsupported operand type(s) for *: 'Point' and 'int'`: the same problem as in section 4, but solved with special methods inside the class, not with methods of `*`. In R with S4, the ambiguity of `mix(1L, 2L)` isn't an error: R picks the method `integer#numeric` and prints a note saying that `numeric#integer` would be valid too. Julia would rather stop.
:::

## Connections

- The methods with one argument from *The type system* (`what_is`) and from *Your own types* (`area`) were already multiple dispatch, with a single position.
- `1 + 2.5` has worked since *Julia as a calculator* because `+` has a method for two numbers of different types that promotes them to a common one, like `promote` in *The type system*.
- `Point{T}` is the type with a parameter from the previous chapter; here it learns to add.
- The `MethodError` from `p * 2` is the one from `half(7.0)`: no method fits those types.
- `sum` of a vector of points works for the same reason that `sum` of a mask counts the `true` values (*Indexing, filters and the dot*): `sum` adds with `+`, and `+` knows what to do with each type.

## What is still missing

Section 6 says that Julia compiles a version of each function for each combination of types, and that this is why dispatch doesn't slow it down. But how long does a Julia program really take? Why is the first call slower than the ones that follow? What makes a function fast or slow, and how do you measure it? That is the next chapter, *Performance*.

## Exercises

1. **Fix the ambiguity.** Add to section 3, before the calls, the method `mix(x::Integer, y::Integer) = "two integers"`. What do `mix(1, 2)` and `mix(1, 2.5)` give now? How many methods does `mix` have?

2. **Predict.** With the `pair_up` from section 1, what do `pair_up(true, 2)`, `pair_up(true, 2.0)`, `pair_up(2//3, 1)` and `pair_up('a', 1)` give? Check it.

3. **Who wins?** Add to section 2 a function `outcome(a::Move, b::Move)` that returns `"wins"` if `beats(a, b)`, `"loses"` if `beats(b, a)` and `"tie"` otherwise. What does it give with a rock and scissors? And with a rock and paper? And with two scissors?

4. **Subtracting points.** Add to section 4 a method for `q - p`, with `Base.:-(a::Point, b::Point)`, and another for `-p`, with a single argument, `Base.:-(a::Point)`. What do `q - p` and `-p` give? Why are they different methods of the same function?

5. **The order matters.** Fix the error in section 4 with `Base.:*(a::Point, k::Real) = k * a`. What do `p * 2` and `2 * p` give now? Which method does the new one use internally?

6. **`total` with other things.** With the `total` from section 5, what happens with `total(["he", "llo"])`? What does the message suggest? And with `total([7])` and with `total([])`?

::::{div}
:class: afondo
7. **The same type.** Define `same_type(x::T, y::T) where {T} = "both are $T"` and `same_type(x, y) = "different types"`. What do `same_type(1, 2)`, `same_type(1, 2.0)`, `same_type("a", "b")` and `same_type(1.5, 2.5)` give?

8. **Integers versus reals of the same type.** Define `k(x::T, y::T) where {T<:Real} = "reals of the same type"` and `k(x::Integer, y::Integer) = "integers"`. What do `k(1, 2)`, `k(1.0, 2.0)` and `k(true, 2)` give? Why isn't `k(1, 2)` an ambiguity?
::::

## Answers

1. `mix(1, 2)` gives `"two integers"`: the new method fits and is more specific than the other two in both positions (`Integer` is below `Number`). `mix(1, 2.5)` still gives `"the integer goes first"`, because the new one doesn't fit with a decimal. `mix` now has 3 methods.
2. `pair_up(true, 2)` gives `"two integers"`, because `Bool` is an `Integer`. `pair_up(true, 2.0)` gives `"an integer and a decimal"`. `pair_up(2//3, 1)` gives `"something else"`: a fraction is neither an integer nor a decimal. `pair_up('a', 1)` gives `"something else"`: a character isn't a number.
3. One way to write it:

   ```julia
   function outcome(a::Move, b::Move)
       if beats(a, b)
           return "wins"
       elseif beats(b, a)
           return "loses"
       else
           return "tie"
       end
   end
   ```

   With `Rock()` and `Scissors()` it gives `"wins"`; with `Rock()` and `Paper()`, `"loses"`; with two `Scissors()`, `"tie"`. `outcome` doesn't need to know the rules: it asks `beats` for them.
4. `q - p` gives `Point{Int64}(2, 2)` and `-p` gives `Point{Int64}(-1, -2)`. They are two methods of the same function `-`, one with two arguments and the other with one: Julia also tells them apart by how many arguments there are, just as `-` with numbers subtracts with two and changes the sign with one.
5. `p * 2` and `2 * p` both give `Point{Int64}(2, 4)`. The new method, `*(a::Point, k::Real)`, simply calls `k * a`: with the number first, which is the method that was already there.
6. `total(["he", "llo"])` gives `MethodError: no method matching +(::String, ::String)`, and the message suggests that you join strings with `*`, not with `+` (*Strings and characters*). `total([7])` gives `7`: `v[2:end]` is empty, and the loop doesn't make any passes. `total([])` gives `BoundsError: attempt to access 0-element Vector{Any} at index [1]`: an empty vector has no first element.

::::{div}
:class: afondo
7. `same_type(1, 2)` gives `"both are Int64"`; `same_type(1, 2.0)` gives `"different types"`, because no `T` is both `Int64` and `Float64`; `same_type("a", "b")` gives `"both are String"`; `same_type(1.5, 2.5)` gives `"both are Float64"`.
8. `k(1, 2)` gives `"integers"`, `k(1.0, 2.0)` gives `"reals of the same type"` and `k(true, 2)` gives `"integers"`: `true` is a `Bool` and `2` an `Int64`, so there is no common `T` and the first method doesn't fit. With `k(1, 2)` both fit, but there is no tie: `Tuple{Integer, Integer}` is a subtype of `Tuple{Real, Real}`, and in the two positions where the first method asks for the same `T`, the second asks for the same type, `Integer`. Julia considers the method for integers more specific.
::::
