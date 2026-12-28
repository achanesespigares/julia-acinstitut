# The project's tests: julia --project=. test/runtests.jl
using Test
isdefined(@__MODULE__, :Epidemic) || include(joinpath(@__DIR__, "..", "src", "Epidemic.jl"))
using .Epidemic

@testset "Epidemic" begin
    data = read_data(joinpath(@__DIR__, "..", "data", "boarding_school.csv"))
    @test length(data) == 14
    @test data[1] == 3 && maximum(data) == 298

    u0 = [N - 1.0, 1.0, 0.0]
    @test sum(sir(u0, 1.67, 0.44)) ≈ 0 atol = 1e-12     # what leaves one group enters another
    @test sum(take_step(u0, 1.0, 1.67, 0.44)) ≈ N       # nobody appears or disappears
    @test all(simulate(0.0, 0.44, 5) .< 1)              # without infections, the outbreak dies out
    @test argmax(simulate(1.67, 0.44, 14)) == 6         # the peak, on the sixth day, as in the data

    e, β, γ = fit(data, 1.0:0.01:2.5, 0.2:0.01:0.8)
    @test (β, γ) == (1.67, 0.44)
    @test e < error2(1.6, 0.44, data)
end
