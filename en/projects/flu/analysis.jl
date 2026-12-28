# The whole project, from the data to the plot: julia --project=. analysis.jl
include(joinpath(@__DIR__, "src", "Epidemic.jl"))
using .Epidemic, Plots

in_bed = read_data(joinpath(@__DIR__, "data", "boarding_school.csv"))
e, β, γ = fit(in_bed, 1.0:0.01:2.5, 0.2:0.01:0.8)
I = simulate(β, γ, 14)

println("β = $β, γ = $γ, error = $(round(e, digits = 1))")
println("R₀ = $(round(β / γ, digits = 2)); peak on day $(argmax(I)), with $(round(Int, maximum(I))) sick boys")

scatter(1:14, in_bed, label = "in bed (data)", xlabel = "day", ylabel = "boys")
plot!(1:14, I, label = "SIR model")
savefig(joinpath(@__DIR__, "flu.svg"))
println("Plot saved in flu.svg")

include(joinpath(@__DIR__, "test", "runtests.jl"))
