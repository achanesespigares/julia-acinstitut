module Derivatives

export differentiate, simplify, evaluate, check

"""
    differentiate(ex, x)

The derivative of the expression `ex` with respect to the variable `x`, as another expression.
It can differentiate numbers, variables, `+`, `-`, `*`, `/`, `^` (with a fixed exponent),
`sin`, `cos`, `exp` and `log`.
"""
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
    elseif op == :- && length(ex.args) == 2
        return :(-$(differentiate(a, x)))
    elseif op == :-
        b = ex.args[3]
        return :($(differentiate(a, x)) - $(differentiate(b, x)))
    elseif op == :* && length(ex.args) > 3
        b = Expr(:call, :*, ex.args[3:end]...)      # a * b * c is a * (b * c)
        return :($(differentiate(a, x)) * $b + $a * $(differentiate(b, x)))
    elseif op == :*
        b = ex.args[3]
        return :($(differentiate(a, x)) * $b + $a * $(differentiate(b, x)))
    elseif op == :/
        b = ex.args[3]
        return :(($(differentiate(a, x)) * $b - $a * $(differentiate(b, x))) / $b ^ 2)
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

"""
    simplify(ex)

Removes what isn't needed from an expression: adding 0, multiplying by 1, multiplying by 0,
raising to 1 or to 0, and the calculations that only have numbers.
"""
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
    elseif op == :^ && args[2] == 0
        return 1
    end
    if (op == :+ || op == :*) && length(args) == 1
        return args[1]
    end
    return Expr(:call, op, args...)
end

"""
    evaluate(ex, x, v)

The number the expression `ex` is worth when the variable `x` is `v`.
"""
evaluate(c::Number, x, v) = c
evaluate(s::Symbol, x, v) = s == x ? v : error("don't know the value of $s")
function evaluate(ex::Expr, x, v)
    op = ex.args[1]
    a = [evaluate(b, x, v) for b in ex.args[2:end]]
    if op == :+
        return sum(a)
    elseif op == :*
        return prod(a)
    elseif op == :-
        return length(a) == 1 ? -a[1] : a[1] - a[2]
    elseif op == :/
        return a[1] / a[2]
    elseif op == :^
        return a[1] ^ a[2]
    elseif op == :sin
        return sin(a[1])
    elseif op == :cos
        return cos(a[1])
    elseif op == :exp
        return exp(a[1])
    elseif op == :log
        return log(a[1])
    end
    error("can't evaluate $op")
end

"""
    check(answer, ex, x)

Is `answer` the derivative of `ex` with respect to `x`? It compares its values with those of
`differentiate(ex, x)` at three points, so it accepts any way of writing it.
"""
function check(answer, ex, x)
    d = differentiate(ex, x)
    for v in [0.5, 1.5, 2.5]
        if !(evaluate(answer, x, v) ≈ evaluate(d, x, v))
            return false
        end
    end
    return true
end

end # module Derivatives
