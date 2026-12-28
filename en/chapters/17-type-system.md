---
title: The type system
subtitle: Every value knows what it is, and Julia uses that to choose what to do with it
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Julia as a calculator* you saw that `7` is an `Int64` and `7.0` a `Float64`, and that they behave differently. In *Your own types* you created your own with `struct`, and a function with two methods, `area(c::Circle)` and `area(r::Rectangle)`. And all through the book, the viewer has written the type of each value next to it: `Vector{Float64}`, `String`, `Dict{String, Int64}`…

## The question

What exactly is a type? Why does the same `+` work for integers, decimals, fractions and vectors? What does the `{Float64}` in `Vector{Float64}` mean? And why does it matter so much to Julia?

## The idea

In Julia, **every value has a type**, and carries it along: `typeof(x)` tells you which. Types form a **tree**: `Int64` is a `Signed` (an integer with a sign), which is an `Integer`, which is a `Real`, which is a `Number`, which is an `Any`. The leaves of the tree, such as `Int64` or `Float64`, are **concrete** types: there are values of them. The branches, such as `Integer` or `Number`, are **abstract**: they are there to group things.

A function can have a different **method** for each type of argument, and on each call Julia chooses the most specific one that fits. This is **multiple dispatch**, Julia's central idea: that is why `+` can add such different things.

And there are types with **parameters**: `Vector{Float64}` is a vector whose elements are all `Float64`. The parameter tells Julia how to store the data, and it is one of the reasons why Julia is fast.

:::{important} The type decides what is done with a value
Julia looks at the type of each argument to decide which method to run, how to store a vector in memory and which conversions to do. That is why it pays to know what type each thing is: a `Vector{Int64}` can't store a 4.5, and `what_is(true)` says “an integer”, because `Bool` is a type of integer.
:::

## Building it

### 1 · Every value has a type

:::{tip} Predict
What type will `[1, 2.5]` be, a vector with an integer and a decimal? And `typeof(Int64)`, the type of a type?
:::

```{code-cell} julia
typeof(42)
typeof(4.2)
typeof(3//4)
typeof("forty")
typeof('c')
typeof(true)
typeof([1, 2, 3])
typeof([1, 2.5])
typeof((1, "one"))
typeof(Int64)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/17-type-system-1.json","config":{"etiqueta":"typeof","idea":"typeof(x) tells you the type of a value. Numbers, strings, characters and logical values each have their own; a vector or a tuple also has, between braces, the types of what it stores.","titulo":"The type of each thing"}}
```

`typeof` tells you the type of any value. `42` is an `Int64`, a 64-bit integer; `4.2` a `Float64`, a 64-bit decimal; `3//4` a `Rational{Int64}`, a fraction whose numerator and denominator are `Int64`. `"forty"` is a `String`, `'c'` a `Char` and `true` a `Bool`.

Containers have, between braces, the type of what they store: `[1, 2, 3]` is a `Vector{Int64}`. The console adds `(alias for Array{Int64, 1})`: a `Vector` is an `Array` with one dimension, and a matrix would be an `Array{Int64, 2}`. In `[1, 2.5]`, Julia converts the 1 into `1.0` so that all the elements have the same type, and the vector is a `Vector{Float64}`. The tuple `(1, "one")`, on the other hand, stores each element with its own type: `Tuple{Int64, String}`.

And types are values too: `typeof(Int64)` is `DataType`, the type of types. That is why you can store them in a variable, pass them to a function or compare them, as in the next section.

### 2 · The tree of types

:::{tip} Predict
Going up from `Int64` with `supertype`, how many steps does it take to reach `Any`? Is `Bool` a type of integer?
:::

```{code-cell} julia
t = Int64
while t != Any
    t = supertype(t)
end
Int64 <: Real
Float64 <: Integer
Bool <: Integer
isabstracttype(Real)
isconcretetype(Int64)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/17-type-system-2.json","config":{"columnas":["t"],"etiqueta":"supertype · <:","fila_en":"fin_iteracion","idea":"supertype(T) gives the type above it in the tree. Going up from Int64 you pass through Signed, Integer, Real and Number until you reach Any, the root. A <: B asks whether A is below B.","titulo":"Climbing the tree of types"}}
```

`supertype(t)` gives the type that is just above `t` in the tree. The loop climbs from `Int64` until it reaches `Any`, the root, and the table shows the path: `Signed`, `Integer`, `Real`, `Number`, `Any`. Five steps. A `Float64` would go up through `AbstractFloat` to `Real`, and there it would meet the integers.

The operator **`<:`** asks whether one type is below another: “is a subtype of”. `Int64 <: Real` is `true`; `Float64 <: Integer` is `false`. And `Bool <: Integer` is `true`: to Julia, `true` and `false` are integers whose values are 1 and 0, and that is why `sum` of a mask counts the `true` values, as in *Indexing, filters and the dot*.

`isabstracttype(Real)` is `true`: there is no value that is just a `Real`, without being something more concrete. `isconcretetype(Int64)` is `true`: `Int64` is a leaf, and `42` is one of its values.

### 3 · A method for each type

:::{tip} Predict
There is one method for `Integer`, another for `AbstractFloat`, another for `Number` and another for anything at all. What will `what_is(true)` say? And `what_is(3//4)`?
:::

```{code-cell} julia
what_is(x::Integer) = "an integer"
what_is(x::AbstractFloat) = "a decimal"
what_is(x::Number) = "another number"
what_is(x) = "not a number"
what_is(7)
what_is(7.5)
what_is(3//4)
what_is("seven")
what_is(true)
half(x::Integer) = x ÷ 2
half(7)
half(7.0)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/17-type-system-3.json","config":{"etiqueta":"multiple dispatch","idea":"x::Integer says that the method is only valid if x is an integer. With several methods, Julia looks at the type of the argument and chooses the most specific one that fits. If none fits, it gives a MethodError.","titulo":"A method for each type"}}
```

`x::Integer` is a **type annotation**: this method is only valid if `x` is some type of integer. The four lines create a single function, `what_is`, with **four methods**, and the viewer keeps count as they are defined.

On each call, Julia looks at the type of the argument and chooses the **most specific** method that fits. `7` is an `Int64`, which is at once `Integer`, `Number` and `Any`: three of the methods fit, and the one for `Integer` wins, the lowest in the tree. `7.5` goes to the one for `AbstractFloat`. `3//4` is a `Rational`, which is neither an integer nor a decimal: the one for `Number` wins. `"seven"` isn't a number, and only the last one fits, which has no type (it is the same as `x::Any`). And `true` is a `Bool`, an integer: “an integer”.

`half(x::Integer)` has only one method. `half(7)` gives `3`, but `half(7.0)` gives a **`MethodError`**: `no method matching half(::Float64)`. Even though `7.0` has the same value as `7`, it is another type, and nobody has said what to do with it. A clear error is better than an unexpected result.

### 4 · The types of containers

:::{tip} Predict
`v` is a `Vector{Int64}`. `push!(v, 4.0)` adds a 4.0 to it. What will happen with `push!(v, 4.5)`?
:::

```{code-cell} julia
v = [1, 2, 3]
eltype(v)
promote(1, 2.5)
r = Real[1, 2.5]
eltype(r)
push!(v, 4.0)
push!(v, 4.5)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/17-type-system-4.json","config":{"etiqueta":"Vector{T} · promote","idea":"A Vector{Int64} only stores Int64. Whatever you add to it is converted to Int64 if that can be done without losing anything, like 4.0; if not, like 4.5, you get an InexactError. Real[…] creates a vector that accepts any real number.","titulo":"A vector stores only one type"}}
```

The parameter of `Vector{Int64}` says what it stores: `eltype(v)`, the type of its elements, is `Int64`. When you write a vector with numbers of several types, Julia **promotes** them to a common type, as `promote(1, 2.5)` does, giving `(1.0, 2.5)`: the integer becomes a decimal, because a decimal can store the 1 without losing anything and an integer can't store the 2.5.

If you want each element to keep its own type, you can put the type of the elements in front of the square brackets: `Real[1, 2.5]` is a `Vector{Real}`, with an `Int64` and a `Float64` inside. It is more flexible but, as the “In depth” section explains, much slower.

A vector doesn't change type after it has been created. `push!(v, 4.0)` works: Julia converts the 4.0 into the integer 4 without losing anything. But `push!(v, 4.5)` gives an **`InexactError: Int64(4.5)`**: the 4.5 doesn't fit in an integer, and Julia would rather warn you than round it without saying anything. It is the same error as in *Your own types*, when we tried to store 2.5 absences in an `Int` field.

### 5 · A type of your own with a parameter

:::{tip} Predict
`Point{T}` asks for `x` and `y` to be of the same type `T`. What type will `Point(3, 4)` be? And what will happen with `Point(1, 2.5)`?
:::

```{code-cell} julia
struct Point{T<:Real}
    x::T
    y::T
end
p = Point(3, 4)
q = Point(1.5, 2.0)
typeof(p)
typeof(q)
distance(a::Point) = sqrt(a.x^2 + a.y^2)
distance(p)
distance(q)
Point(1, 2.5)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/17-type-system-5.json","config":{"etiqueta":"struct with a parameter","idea":"Point{T} is a family of types, one for each T: Point{Int64}, Point{Float64}… Julia works out T from the arguments. Since x and y have to be of the same T, Point(1, 2.5) doesn't fit.","titulo":"A point of any type of number"}}
```

`struct Point{T<:Real}` defines a **family** of types with a parameter, `T`, which can be any subtype of `Real`. Both fields are of type `T`, the same one. It is like `Vector{T}`, but made by you.

When it builds `Point(3, 4)`, Julia looks at the arguments, sees two `Int64` values and works out that `T = Int64`: `p` is a `Point{Int64}`. With `Point(1.5, 2.0)`, `q` is a `Point{Float64}`. They are two different types, although both are `Point`.

`distance(a::Point)` works for any `Point`, whatever its `T`: it gives `5.0` with `p` and `2.5` with `q`. But `Point(1, 2.5)` gives a `MethodError`: one argument is an `Int64` and the other a `Float64`, and there is no `T` that is both at once. Julia doesn't promote them on its own, because the type says that both fields have to be of the same `T`. If you want it in decimals, `Point{Float64}(1, 2.5)` says so explicitly and converts the 1.

::::{div}
:class: afondo
### 6 · Bits, invariance and speed

**A concrete type says how many bytes it takes up.** `sizeof(1)` and `sizeof(1.0)` are `8`: 64 bits each. But they don't mean the same thing: `bitstring(1.0)` gives `0011111111110000…0000`, the sign, the exponent and the mantissa of a floating-point number, the kind you met in the chapter *Julia as a calculator*, and the integer `1` would be 63 zeros and a one. The type is what tells Julia how to read those 64 bits.

**Why `Vector{Real}` is slow.** A `Vector{Float64}` stores the numbers one after another, 8 bytes each, and Julia knows that they are all `Float64`: it can add them without asking. A `Vector{Real}` stores in each box the address of a number, which can be of any type, and on each addition Julia has to go and get it and look at what it is. With ten million numbers, adding up the `Vector{Real}` took about 18 times longer than the `Vector{Float64}` (0.21 s compared with 0.012 s on the test computer) and took up three times as much memory (240 MB compared with 80 MB). It is one of the tips in the chapter *Performance*: use concrete types in containers.

**Invariance.** `Int64 <: Real` is `true`, but `Vector{Int64} <: Vector{Real}` is `false`. A `Vector{Real}` has to be able to store a 2.5, and a `Vector{Int64}` can't, so it isn't “a kind of” `Vector{Real}`. To say “a vector of any type of real number” you write `Vector{<:Real}`, and `Vector{Int64} <: Vector{<:Real}` is `true`. That is why a function that should accept vectors of integers and of decimals is written `f(v::Vector{<:Real})`, or simply `f(v::AbstractVector)`.

**The children of a type.** `subtypes(Integer)` gives `Bool`, `Signed` and `Unsigned` (integers without a sign, such as `UInt8`); `subtypes(Real)` gives `AbstractFloat`, `AbstractIrrational` (where `π` belongs), `Integer` and `Rational`. `subtypes` comes in the InteractiveUtils package, which the REPL loads by itself; in a file you have to write `using InteractiveUtils`.

**`Union` and `nothing`.** `findfirst(==(7), [1, 2, 3])` doesn't find anything and returns `nothing`, whose type is `Nothing`. So `findfirst` can return an `Int64` or a `Nothing`: its result is of type `Union{Nothing, Int64}`, a type that is “one of these two”. With `x === nothing` you check which one you got.

**And in the lab.** The five programs work in the lab, with the same types as Julia, `Point{T}` included. When there is something it can't do yet (`bitstring`, `subtypes`, `Union`, types with 32 bits or without a sign), it tells you so and sends you to the cloud.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| The type of a value | `typeof(42)` → `Int64` | `type(42)` → `int` | `class(42)` → `"numeric"`, `typeof(42)` → `"double"` |
| Is it of this type? | `42 isa Integer` | `isinstance(42, int)` | `is.integer(42)` → `FALSE` (`42L` is) |
| A method for each type | multiple dispatch: `f(x::Integer)`, `f(x::AbstractFloat)` | one method per class, or `functools.singledispatch` (only by the first argument) | S3: `f.integer`, `f.numeric`, by the class of the first argument |
| Container of a single type | `Vector{Float64}` | `numpy.array([...], dtype = float)` (a list stores anything) | an atomic vector (`c(1, 2.5)` is all `double`) |

In Python and in R, everyday numbers are not like Julia's: Python's `int` has no size limit (it doesn't wrap around, but it is slower), and in R `42` is a decimal; the integer is written `42L`. And dispatch in Python and in R's S3 only looks at the first argument; Julia's looks at all of them at once.
:::

## Connections

- The types from *Julia as a calculator* (`Int64`, `Float64`, integers that wrap around) are the leaves of the tree in this chapter.
- `struct` and methods for types of your own were in *Your own types*; here they get a parameter.
- `Vector{Float64}`, `Dict{String, Int64}` and `Rational{Int64}`, which the viewer has been writing since the beginning, are types with parameters.
- The `InexactError` from `push!(v, 4.5)` is the one from the absences in *Your own types*; the `MethodError` is the one from `average` with a vector.
- `Bool <: Integer` explains why `sum` and `count` of a mask count the `true` values (*Indexing, filters and the dot*).
- The promotion in `[1, 2.5]` is the same one you get in `1 + 2.5`.

## What is still missing

We have seen that Julia chooses a method according to the type of an argument. But `+` doesn't have one argument, it has two: how does it choose between adding an integer and a decimal, a decimal and a fraction, or two vectors? And what happens if two methods fit equally well? Choosing by looking at the types of all the arguments at once is **multiple dispatch**, and it is the next chapter.

## Exercises

1. **Predict the type.** What type is the result of each of these? `1 + 2.0`, `3//1 + 1`, `2^3`, `2.0^3`, `7 ÷ 2` and `7 / 2`. Check it with `typeof`.

2. **Other paths.** Change section 2 to climb from `Float64`, from `Bool` and from `String`. Which types does each one pass through? Where do `Float64` and `Bool` meet?

3. **One more method.** Add the method `what_is(x::Bool) = "a logical value"` to section 3. What does `what_is(true)` say now? And `what_is(7)`? How many methods does `what_is` have?

4. **Predict.** What type are `[1, true]`, `[1, 2//3]` and `[1.5, 2//3]`? What does Julia write for each one?

5. **A point in space.** Define `Point3{T<:Real}` with three fields, `x`, `y` and `z`, and a function `distance` for it. What do `Point3(1, 2, 2)` and its distance give? And `Point3{Float64}(1, 2, 2)`?

6. **Double any number.** Define `double(x::Number) = 2 * x`. What do `double(true)`, `double(3//4)` and `double("two")` give? What type is `double(true)`?

::::{div}
:class: afondo
7. **Invariance.** Define `add_up(v::Vector{Real}) = sum(v)` and call `add_up([1, 2])`. Why does it fail? Fix it with `Vector{<:Real}` and try it with `[1, 2]` and with `[1.5, 2.0]`. With which vector would the first version work?

8. **Two parameters.** Define `struct Duo{A, B}` with the fields `left::A` and `right::B`, without bounds. What types are `Duo(1, "one")` and `Duo(2.5, 'x')`? Why is there no error here with two different types, when there is one with `Point(1, 2.5)`?
::::

## Answers

1. `Float64` (the integer is promoted), `Rational{Int64}` (the 1 is converted to `1//1`), `Int64` (a power of integers is still an integer), `Float64`, `Int64` (`÷` is integer division) and `Float64` (`/` always gives decimals, even when the division is exact).
2. `Float64` passes through `AbstractFloat`, `Real`, `Number` and `Any`; `Bool` through `Integer`, `Real`, `Number` and `Any`; `String` through `AbstractString` and `Any`. `Float64` and `Bool` meet at `Real`: both are real numbers. `String` doesn't meet them until `Any`, the root.
3. `what_is(true)` gives `"a logical value"`: `Bool` is lower in the tree than `Integer`, so its method is more specific. `what_is(7)` still gives `"an integer"`, because an `Int64` isn't a `Bool`. Now `what_is` has 5 methods.
4. `[1, true]` is a `Vector{Int64}`, `[1, 1]`: `true` is converted to the integer 1. `[1, 2//3]` is a `Vector{Rational{Int64}}`, and Julia writes it as `Rational{Int64}[1, 2//3]` (the 1 is `1//1`). `[1.5, 2//3]` is a `Vector{Float64}`: `[1.5, 0.6666666666666666]`, because a fraction and a decimal are promoted to a decimal.
5. `Point3(1, 2, 2)` is a `Point3{Int64}(1, 2, 2)`, and its distance, `sqrt(1 + 4 + 4)`, is `3.0`. `Point3{Float64}(1, 2, 2)` converts all three to decimals: `Point3{Float64}(1.0, 2.0, 2.0)`.
6. `double(true)` gives `2`, an `Int64`: `true` is a number (`Bool <: Number`), and `2 * true` is the integer 2. `double(3//4)` gives `3//2`. `double("two")` gives `MethodError: no method matching double(::String)`: a string isn't a `Number`.

::::{div}
:class: afondo
7. `add_up([1, 2])` gives `MethodError: no method matching add_up(::Vector{Int64})`: a `Vector{Int64}` isn't a `Vector{Real}`, even though `Int64` is a `Real` (invariance). With `add_up(v::Vector{<:Real})`, `add_up([1, 2])` gives `3` and `add_up([1.5, 2.0])` gives `3.5`. The first version would only work with a vector that really is a `Vector{Real}`, such as `Real[1, 2.5]`.
8. `Duo(1, "one")` is a `Duo{Int64, String}`, and `Duo(2.5, 'x')` a `Duo{Float64, Char}`. There is no error because each field has its own parameter, `A` and `B`, which can be different. In `Point`, both fields share the same `T`, and one `T` can't be `Int64` and `Float64` at the same time.
::::
