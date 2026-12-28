# The package's tests: using Pkg; Pkg.test("Derivatives"), or ] test
using Derivatives
using Test

@testset "differentiate" begin
    @test differentiate(7, :x) == 0
    @test differentiate(:x, :x) == 1
    @test differentiate(:y, :x) == 0
    @test simplify(differentiate(:(x^2 + 3x + 1), :x)) == :(2x + 3)
    @test simplify(differentiate(:(sin(x^2)), :x)) == :(cos(x ^ 2) * (2x))
    @test_throws ErrorException differentiate(:(tan(x)), :x)
end

@testset "simplify" begin
    @test simplify(:(0 + x)) == :x
    @test simplify(:(1 * x * 1)) == :x
    @test simplify(:(0 * sin(x))) == 0
    @test simplify(:(x ^ (2 - 1))) == :x
end

@testset "check" begin
    @test check(:(2x + 3), :(x^2 + 3x + 1), :x)
    @test check(:(3 + 2x), :(x^2 + 3x + 1), :x)         # in another order, it is right too
    @test check(:(2 * cos(2x)), :(sin(2x)), :x)
    @test !check(:(cos(2x)), :(sin(2x)), :x)            # the chain rule is missing
    @test !check(:(2x), :(x^2 + 3x + 1), :x)
end
