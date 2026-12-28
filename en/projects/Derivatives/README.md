# Derivatives

Project 2 in the book *Mirar y ver · Julia · how your code thinks* (AC Institut).

A Julia package that differentiates expressions rule by rule (`differentiate`), removes what isn't needed (`simplify`), calculates their value (`evaluate`) and checks whether the derivative a student has written is correct, however it is written (`check`).

```julia
julia> using Derivatives

julia> simplify(differentiate(:(sin(x^2)), :x))
:(cos(x ^ 2) * (2x))

julia> check(:(2 * cos(2x)), :(sin(2x)), :x)
true
```

- From this folder: `julia --project=.` and `using Derivatives`.
- The tests: `julia --project=. -e 'using Pkg; Pkg.test()'`.
- `notebook.jl`: open it in Pluto (`using Pluto; Pluto.run()`) to check derivatives in class.

It can differentiate numbers, variables, `+`, `-`, `*`, `/`, `^` with a fixed exponent, `sin`, `cos`, `exp` and `log`.
