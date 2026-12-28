---
title: Performance
subtitle: Before you time anything, count; and make sure Julia can foresee the types
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In *Multiple dispatch* you saw that Julia compiles a version of each function for each combination of types, and that is why it can be as fast as a compiled language. In *Matrices*, that going through a matrix by columns was about ten times faster than by rows, and in *The type system*, that adding up a `Vector{Real}` took about 18 times longer than a `Vector{Float64}`.

## The question

What makes a program fast or slow? How do you measure it without fooling yourself? Why does the first call to a function take longer than the ones that follow? And what can I change in my code so that Julia goes faster?

## The idea

What counts most is **how much work** the program does: searching a million numbers one by one doesn't take a few seconds more than cutting them in half each time: it takes thousands of times longer. You can see that by counting the steps, without a clock.

After that, Julia needs to be **able to foresee the types**. When it knows in advance that a variable or a field is always a `Float64`, it compiles direct code; when it can't know (a field with an abstract type, a global variable that might change), it has to check at each step. And it pays **not to do extra work**: prepare a vector at its full size instead of making it grow, remember what has already been calculated.

:::{important} First count, then measure
A good algorithm can make a program thousands of times faster; a detail about types makes it tens of times faster. That is why this chapter counts steps in the viewers, which give the same on any computer, and leaves the times for the text. The times were measured on the test computer (a server with an Intel Xeon processor at 2.1 GHz) with BenchmarkTools 1.8.0, and on yours they will be different: what matters is how much faster one is than the other.
:::

## Building it

### 1 · Counting the work

:::{tip} Predict
The vector has 16 sorted numbers. Looking at them one by one, finding the 97 takes 15 comparisons. If you always cut in half, how many will you need?
:::

```{code-cell} julia
v = [2, 5, 8, 12, 16, 23, 38, 41, 56, 72, 75, 81, 90, 94, 97, 99]
x = 97
lo = 1
hi = length(v)
steps = 0
while lo <= hi
    steps += 1
    m = (lo + hi) ÷ 2
    if v[m] == x
        break
    elseif v[m] < x
        lo = m + 1
    else
        hi = m - 1
    end
end
steps
findfirst(==(x), v)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/19-performance-1.json","config":{"columnas":["steps","lo","m","hi"],"etiqueta":"binary search","fila_en":"fin_iteracion","idea":"In a sorted vector, looking at the element in the middle tells you which half holds what you are looking for. Each step discards half of what is left: with 16 numbers, 4 steps are enough, and with a million, 20.","titulo":"Cutting in half"}}
```

This is **binary search**. `lo` and `hi` mark the piece of the vector where the 97 may be. On each pass you look at the element in the middle, `v[m]`: if it is less than 97, the 97 has to be to its right, and `lo` jumps to `m + 1`; if it is greater, to its left. The table shows how the piece gets narrower: from 16 boxes to 8, to 4, to 2, and on the fourth step `v[15]` is the 97.

`findfirst(==(x), v)` searches in the other way, looking from the beginning, and finds it in position 15: fifteen comparisons. With 16 numbers the difference is small, but each step of the binary search **cuts in half** what is left, so the number of steps grows very slowly: 1024 numbers need at most 11 steps, and a million, 20. Looking one by one, a million numbers are a million comparisons.

Measured with a million odd numbers and looking for the last one, looking one by one took 0.31 milliseconds and cutting in half took 24 nanoseconds: about thirteen thousand times less. No trick with types gives you anything like that. That is why the first thing to do, before you time anything, is to ask yourself how much work the program does. Julia has its own binary search, `searchsortedfirst(v, x)`: it gives 15 without you having to write the loop.

### 2 · Not repeating the work

:::{tip} Predict
Without remembering anything, `fib(8)` takes 41 calls. If you store each result in a dictionary, how many calls will you need? And the second time you ask for `fib(8)`?
:::

```{code-cell} julia
function fib(n, memo)
    if haskey(memo, n)
        return memo[n]
    end
    r = n <= 2 ? 1 : fib(n - 1, memo) + fib(n - 2, memo)
    memo[n] = r
    return r
end
memo = Dict{Int, Int}()
fib(8, memo)
fib(8, memo)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/19-performance-2.json","config":{"etiqueta":"memoization","idea":"Each Fibonacci number is calculated only once and stored in memo. The next time you need it, you read it from the dictionary instead of calculating it again. This is memoization.","titulo":"Remembering what has already been calculated"}}
```

Each Fibonacci number is the sum of the two before it: 1, 1, 2, 3, 5, 8, 13, 21. Written just like that, `fib(n) = n <= 2 ? 1 : fib(n - 1) + fib(n - 2)`, the function calculates the same thing a huge number of times: `fib(8)` asks for `fib(7)` and `fib(6)`, but `fib(7)` asks for `fib(6)` again, and so on all the way down. That is 41 calls for `fib(8)`, and 1,664,079 for `fib(30)`: the work grows by more than half with each new number.

This version takes a dictionary, `memo`, where it stores each result as soon as it calculates it. Before calculating, it uses `haskey` to see whether it already has it. The viewer shows how the chain of calls goes down to `fib(1)` and `fib(2)`, and how, on the way back, `memo` fills up: when `fib(4)` needs `fib(2)`, it is already in the dictionary. In all, 13 calls instead of 41. And the second time you ask for `fib(8)`, one is enough: the result was already stored.

Storing results so as not to calculate them again is called **memoization**. With `fib(30)`, the version without memory took 2.9 milliseconds and the one with `memo` 0.7 microseconds, counting the time it takes to create the dictionary: about four thousand times less, with 57 calls instead of 1,664,079.

### 3 · Preparing the space

:::{tip} Predict
Both functions give the same vector. What is the difference in what they do with memory?
:::

```{code-cell} julia
function squares_push(n)
    v = Int[]
    for i in 1:n
        push!(v, i^2)
    end
    return v
end
function squares_zeros(n)
    v = zeros(Int, n)
    for i in 1:n
        v[i] = i^2
    end
    return v
end
squares_push(5)
squares_zeros(5)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/19-performance-3.json","config":{"etiqueta":"preallocating","idea":"push! makes the vector grow one by one, and every now and then Julia has to find a bigger place for it and copy it. zeros(Int, n) prepares a vector of the right size from the start, and the loop only fills in boxes.","titulo":"A vector that grows and a vector that starts at its full size"}}
```

Both functions return `[1, 4, 9, 16, 25]`, but the viewer shows the difference. `squares_push` starts with an empty vector, `Int[]`, which **gains an element** on each pass. `squares_zeros` starts with `zeros(Int, n)`, a vector of five zeros, and on each pass it **changes a box**: the vector has its full size from the start.

To grow, a vector needs space in memory. Julia sets aside a little more than it needs, but when that fills up it has to look for another, bigger place and copy everything there. With a million squares, `squares_push` took 2.1 milliseconds and asked for memory 31 times (29.7 MB in all); `squares_zeros` took 0.52 milliseconds and asked 3 times (8 MB, exactly the million integers of 8 bytes). When you know how many elements a vector will have, prepare it at its full size. And a comprehension, `[i^2 for i in 1:n]`, also knows its size in advance: that is exercise 4.

### 4 · Letting Julia foresee the types

:::{tip} Predict
Both boxes store a real number. If Julia looks only at the type `RealBox`, can it know what type `x` is? And with `Box{Float64}`?
:::

```{code-cell} julia
struct RealBox
    x::Real
end
struct Box{T<:Real}
    x::T
end
function add_boxes(bs)
    s = 0.0
    for b in bs
        s += b.x
    end
    return s
end
br = [RealBox(1.5), RealBox(2)]
bp = [Box(1.5), Box(2.5)]
add_boxes(br)
add_boxes(bp)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/19-performance-4.json","config":{"etiqueta":"fields of a concrete type","idea":"The field x::Real accepts any real number: one box can store a Float64 and another an Int64, and the type RealBox doesn't say which. Box{T} carries the type of the field in its own type: in a Box{Float64}, x is always a Float64.","titulo":"An abstract field and a field with a parameter"}}
```

`RealBox` has a field of an **abstract** type, `x::Real`, and the viewer shows it: the first box stores a `Float64` and the second an `Int64`, even though both are of the same type, `RealBox`. When `add_boxes` receives a `Vector{RealBox}`, Julia can't know when it compiles what type each `b.x` will be: it has to look box by box, on each pass.

`Box{T<:Real}` is like the `Point{T}` in *The type system*: the type of the field is part of the type of the box. `bp` is a `Vector{Box{Float64}}`, and from that Julia knows that each `b.x` is a `Float64`, so it compiles a direct addition, without asking anything.

With a million boxes, adding up the `RealBox` ones took 15.7 milliseconds and the `Box{Float64}` ones 0.59: about 27 times less. Also, to add up the `RealBox` ones Julia asked for 16 MB of memory, and for the others, none. The Julia manual says it in its performance tips: avoid fields with an abstract type. It is the same reason why a `Vector{Real}` was slower than a `Vector{Float64}`.

### 5 · Inside a function

:::{tip} Predict
The loop at the top and the function below it do the same sum. Where does `total` live in each case?
:::

```{code-cell} julia
n = 4
total = 0.0
for i in 1:n
    total += i / 2
end
total
function add_halves(n)
    total = 0.0
    for i in 1:n
        total += i / 2
    end
    return total
end
add_halves(4)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/19-performance-5.json","config":{"columnas":["i","total"],"etiqueta":"globals and locals","fila_en":"fin_iteracion","idea":"At the top, total is a global variable: any line of the program could change it, even its type. Inside the function, total is local and its type doesn't change, so Julia can compile the function for that type.","titulo":"The same loop, outside and inside a function"}}
```

Both pieces add `0.5 + 1.0 + 1.5 + 2.0` and give `5.0`. At the top, `total` is a **global** variable, one that belongs to the main program, and the table shows it changing pass by pass. Below, `total` is **local**: it lives in the space of the call to `add_halves` and disappears when the call ends, as in *Functions*.

For the machine, the difference is enormous. A global variable can change at any moment, from anywhere, and even change type: after the loop you could write `total = "hello"`. So Julia can't compile the loop at the top assuming that `total` is a `Float64`, and on each pass it has to check what is in it. Inside the function, `total` starts out as `0.0` and only decimals are added to it, so Julia compiles direct code for decimals.

With ten million passes, the global loop took 2.5 seconds and the function 0.007 seconds: about 360 times less. It is the first piece of advice in Julia's performance manual: code that has to go fast goes inside a function. If you really need a global, declare it with `const` or give it a type, `total::Float64 = 0.0`, the first time you use it, and Julia will know what to expect.

::::{div}
:class: afondo
### 6 · Measuring without fooling yourself

**`@time` and the first call.** `@time f(x)` runs `f(x)` and prints how long it took and how much memory it asked for. The first time you call a function with new types, Julia compiles it, and that costs time too. In Julia 1.13, `@time add_halves(10^7)` typed just like that in the REPL doesn't count the compilation, because Julia compiles the call before it starts the stopwatch; with `@time @eval add_halves(10^7)` it does:

```julia
julia> @time @eval add_halves(10^7)
  0.021058 seconds (4.65 k allocations: 231.938 KiB, 64.79% compilation time)
2.50000025e13

julia> @time @eval add_halves(10^7)
  0.007117 seconds (77 allocations: 3.047 KiB)
2.50000025e13
```

Two thirds of the first run was spent compiling. That is why a measurement that matters is never made with the first call.

**BenchmarkTools.** The BenchmarkTools package repeats the call many times and gives the shortest time (`@btime`) or a summary with the mean and the spread (`@benchmark`). Outside variables are written with `$`, as in `@btime binary_search($v, $x)`, so that the cost of reading a global isn't counted. That is how the times in this chapter were measured.

**`@code_warntype`: seeing what Julia knows.** `@code_warntype add_halves(10)` shows the type Julia has inferred for each variable. If the function started with `total = 0` instead of `total = 0.0`, `total` would first be an `Int64` and then a `Float64`, and `@code_warntype` would mark it in yellow as `Union{Float64, Int64}`: a variable that changes type. The manual advises against that. In this particular case, both versions took the same time (0.006 s), because Julia knows how to handle a union of only two types well; with abstract fields, abstract containers or globals, on the other hand, the difference is the one in sections 4 and 5.

**Other tips from the manual.** The *Performance Tips* page in the Julia manual has these and a few more: going through matrices by columns (*Matrices*), using views instead of copies for the slices of a vector (the chapter *Memory: copies and views*), fusing operations with the dot (*Indexing, filters and the dot*) and splitting a function into methods for concrete types.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia. What it doesn't do is measure: `@time`, `@btime`, `@allocated` and `@code_warntype` depend on the computer and on how Julia compiles internally, and the lab tells you to try them in the cloud or on your computer. The lab's interpreter doesn't compile anything: it goes line by line, and that is why there is no point in timing it.
::::

(calling-c)=
### 7 · Calling C in one line

In Python and in R, the advice for going fast is to call functions written in C (you will see it in the box below). Julia can call them too, and with nothing in between: you use a function from a C library in a single line, with the `@ccall` macro.

:::{tip} Predict
A C library stores the code of each function and its name, but not the types it receives. If you get the type of an argument wrong, who do you think notices?
:::

```julia
julia> @ccall strlen("home"::Cstring)::Csize_t
0x0000000000000004

julia> @ccall abs(-5::Cint)::Cint
5

julia> @ccall "libm.so.6".cos(1.0::Cdouble)::Cdouble
0.5403023058681398
```

You write the call like the declaration of the function in C: the name, each argument with `::` and its C type, and after the parenthesis the type it returns. `strlen` and `abs` are in the basic C library, which Julia already has loaded, and you don't have to say where. `cos` is in the math library, `libm`, and its name goes in front, with a dot: `"libm.so.6"` is the name of the file on Linux. It gives the same as Julia's `cos(1.0)`.

The basic C types have names in Julia that start with `C`:

| In C | In Julia | What it is in Julia |
|---|---|---|
| `int` | `Cint` | `Int32` |
| `double` | `Cdouble` | `Float64` |
| `size_t` | `Csize_t` | `UInt64`; that is why `strlen` gives `0x0000000000000004`, an unsigned 4 |
| `char *`, a string | `Cstring` | the address of the string's bytes, which in C end with a zero |
| `T *`, any address | `Ptr{T}` | an address, such as `Ptr{Cchar}` |

When a C function returns an address, Julia receives it as a `Ptr`. `strchr` looks for a letter in a string and returns the address where it is, or `NULL` if it isn't there, and `unsafe_string` reads from an address up to the zero:

```julia
julia> p = @ccall strchr("home"::Cstring, 'm'::Cint)::Ptr{Cchar};

julia> unsafe_string(p)
"me"

julia> q = @ccall strchr("home"::Cstring, 'z'::Cint)::Ptr{Cchar}
Ptr{Int8}(0x0000000000000000)

julia> unsafe_string(q)
ERROR: ArgumentError: cannot convert NULL to string
```

**If you get a type wrong.** Julia checks what it can: it converts each value to the type you write, and if it can't, it stops. `@ccall strlen(42::Cstring)::Csize_t` gives a `MethodError` (a number isn't a string), and with `"ho\0me"` it gives `ArgumentError: embedded NULs are not allowed in C strings`, because C would cut the string at that zero. What it can't check is that the declaration you write is the true one: the library only gives it the address of `abs`, not its types. If you write that `abs` receives a decimal, Julia believes you and puts it where decimals go, while `abs` reads where integers go:

```julia
julia> @ccall abs(-5.0::Cdouble)::Cint
0
```

In a freshly opened session we got `0`; after other calls, `765033280` or `340165824`: whatever happened to be in that place. Without any warning. And if you pass it an address that belongs to nobody, `@ccall strlen(C_NULL::Ptr{UInt8})::Csize_t`, there is no exception to catch with `try`: Julia prints `signal 11 (1): Segmentation fault` and the whole session closes. It is the same thing that happens in Python with `ctypes`: on the other side of the boundary there is no safety net, and the only thing that protects you is writing the declaration correctly.

**No separate module.** In Python, to use a C function you need a go-between: `ctypes`, which translates the values on each call, or an extension module written and compiled separately. In Julia, `@ccall` is just another call, and Julia compiles it with the rest of the code. You can see this with `@code_llvm`, which shows what Julia compiles, on a function that wraps it:

```julia
julia> my_cos(x) = @ccall "libm.so.6".cos(x::Cdouble)::Cdouble;

julia> @code_llvm debuginfo=:none my_cos(1.0)
; Function Signature: my_cos(Float64)
define double @julia_my_cos_784(double %"x::Float64") local_unnamed_addr #0 {
top:
  %0 = call double @jlplt_cos_789_got.jit(double %"x::Float64")
  ret double %0
}
```

Two instructions: call `cos` with the decimal and return whatever it gives. That is why crossing over costs almost nothing. Measured with BenchmarkTools, `my_cos(1.0)` took 5.1 nanoseconds, and Julia's `cos`, which is written in Julia, 4.2. From Python, with `ctypes`, the same `cos` from `libm` took 228 nanoseconds per call, and `math.cos` took 36: almost all the time is spent crossing over.

In the browser lab there are no C libraries to call, and `@ccall` sends you to the cloud or to your computer.

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Time something | `@time`, `@btime` from BenchmarkTools | `time.perf_counter()`, the `timeit` module | `system.time()`, the `bench` package |
| A loop of ten million additions | 0.007 s inside a function | 0.28 s; with NumPy, without a loop, 0.066 s | 0.27 s; vectorized, `sum((1:1e7) / 2)`, 0.11 s |
| The usual advice | write the loop inside a function | avoid loops: use NumPy | avoid loops: vectorize |
| Remember results | a `Dict` by hand, or the Memoize package | `functools.lru_cache` | the `memoise` package |

The times are for the same sum as in section 5, measured on the same computer with Python 3.13 and NumPy 2.5.3, and with R 4.3.3. In Python and in R, the advice is not to write loops and to call functions written in C. In Julia, the loop you write yourself, inside a function, is already as fast as those functions: you don't need to switch languages to go fast.
:::

## Connections

- The order of the boxes from *Matrices* (going by columns, ten times faster) is another tip from the same manual.
- The slow `Vector{Real}` from *The type system* and the field `x::Real` in section 4 are the same problem: a type that Julia can't foresee.
- The versions compiled for each combination of types from *Multiple dispatch* are the reason why the first call takes longer.
- A global `total` compared with a local one is the scope from *Deciding and repeating* and *Functions*, now seen from the point of view of speed.
- `Cstring` is the C string, an address and a zero at the end: in the C book, [*Cadenas: un cero al final*](https://c.antonychanes.com/capitulos/cadenas) (in Spanish).
- The same boundary, seen from Python with `ctypes`, and what it costs to cross it: in the Rust book, [*Rust desde Python y con C*](https://rust.antonychanes.com/capitulos/frontera) (in Spanish).
- `memo` is a dictionary from *Tuples and dictionaries*: looking up a key costs about the same with 10 keys as with a million, thanks to the hash table.

## What is still missing

`@time`, `@btime`, `@eval`, `@code_warntype`… and before that `@view`. What is that `@`? They aren't functions: a function receives values, and `@time` receives the code itself, `add_halves(10^7)`, and wraps a stopwatch around it before running it. Code that writes code: this is **metaprogramming**, the next chapter.

## Exercises

1. **Other numbers.** Change `x` in section 1 to `2`, to `50` (which isn't there) and to `99`. How many steps does the binary search take in each case? And looking one by one?

2. **Predict.** How many steps does the binary search need at most with 1024 numbers? And with a million? Why does the vector have to be sorted?

3. **Counting the calls.** Write the version without memory, `fib(n) = n <= 2 ? 1 : fib(n - 1) + fib(n - 2)`, and count its calls with a global variable: `calls = 0` before, and `global calls += 1` at the start of the function (written with `function`). How many calls does `fib(8)` make?

4. **A comprehension.** Write `squares(n) = [i^2 for i in 1:n]`. Does it give the same as the functions in section 3? Which of the three do you think is fastest with a million?

5. **A type that changes.** Define `half_or_zero(x) = x > 0 ? x / 2 : 0`. What type is `half_or_zero(4)`? And `half_or_zero(-4)`? Fix it so that it always returns the same type.

6. **A global that changes.** Write `n = 10` and `add_n() = sum(1:n)`, which uses the global `n` without receiving it. What does `add_n()` give? Then write `n = "ten"` and call it again. What does this tell you about why Julia can't compile fast code with a global?

::::{div}
:class: afondo
7. **Julia's search.** Try `searchsortedfirst(v, 97)` and `searchsortedfirst(v, 50)` with the vector from section 1. What does it return when the number isn't there? Also try it with an unsorted vector, `[9, 2, 7, 1, 8]`, looking for the 9.

8. **Measuring for real.** In the cloud or on your computer, put the loop from section 1 in a function `binary_search(v, x)` and, with `using BenchmarkTools`, measure `@btime binary_search($v, $x)` and a one-by-one search with a vector of a million numbers. How many times faster is the binary one on your computer? What happens if you remove the `$`?
::::

## Answers

1. With `x = 2`, 4 steps: the piece narrows toward the left until it reaches `v[1]`; looking one by one, 1 step, because it is the first. With `x = 50`, 4 steps until `lo` goes past `hi` and the loop ends without finding it; one by one, 16 comparisons to find out that it isn't there. With `x = 99`, 5 steps; one by one, 16. Binary search doesn't always win with small vectors, but it never takes more than 5 steps with 16 numbers.
2. With 1024 numbers, 11 steps: each step cuts in half, and 1024 is down to 1 after cutting it 10 times, plus the step that checks it. With a million, 20. The vector has to be sorted because the rule “if `v[m]` is less than `x`, `x` is to its right” is only true in a sorted vector; with an unsorted one, the search discards halves where the number could be.
3. One way:

   ```julia
   calls = 0
   function fib(n)
       global calls += 1
       return n <= 2 ? 1 : fib(n - 1) + fib(n - 2)
   end
   fib(8)
   calls
   ```

   `fib(8)` gives `21`, and `calls` is `41`, compared with 13 in the version with `memo`.
4. Yes, `squares(5)` gives `[1, 4, 9, 16, 25]`. With a million, it was the fastest of the three on the test computer: 0.31 milliseconds, compared with 0.52 for `squares_zeros` and 2.1 for `squares_push`. A comprehension over `1:n` knows in advance how many elements it will have, and it doesn't have to fill the vector with zeros first.
5. `half_or_zero(4)` gives `2.0`, a `Float64`, and `half_or_zero(-4)` gives `0`, an `Int64`: the type depends on the value, not just on the type of the argument. You fix it by returning `0.0` instead of `0` (or `zero(x / 2)`): `half_or_zero(x) = x > 0 ? x / 2 : 0.0`.
6. `add_n()` gives `55`. With `n = "ten"`, it gives `MethodError: no method matching (::Colon)(::Int64, ::String)`: `1:n` is no longer a range. The same function, without any change, receives another type, because the global can change at any moment. Julia can't compile `add_n` assuming that `n` is an integer, and it has to check every time.

::::{div}
:class: afondo
7. `searchsortedfirst(v, 97)` gives `15`, and `searchsortedfirst(v, 50)` gives `9`: the position where the 50 would go for the vector to stay sorted (before the 56). With `[9, 2, 7, 1, 8]`, looking for the 9 gives `6`, as if the 9 went after all of them, even though it is the first one: Julia assumes that the vector is sorted and doesn't check it. The lab does the same search step by step and gives the same.
8. It depends on the computer. On the test one, with a million odd numbers and looking for the last one, the binary search took 24 nanoseconds and the one-by-one search 0.31 milliseconds: about thirteen thousand times longer. Without the `$`, `v` and `x` are globals inside the measurement, and BenchmarkTools also counts the cost of reading them without knowing their type: on the test computer, the binary search went from 24 to 33 nanoseconds.
::::
