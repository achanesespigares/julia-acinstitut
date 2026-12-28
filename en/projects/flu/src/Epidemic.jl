# Epidemic: the SIR model of the boarding school flu outbreak (1978)
module Epidemic

export N, read_data, sir, take_step, simulate, error2, fit

const N = 763          # the boys at the school

# Reads the in_bed column of the data file
function read_data(path)
    lines = readlines(path)
    in_bed = Int[]
    for l in lines[2:end]
        parts = split(l, ",")
        push!(in_bed, parse(Int, parts[3]))
    end
    return in_bed
end

# How much susceptible (S), infected (I) and recovered (R) change in a day
function sir(u, β, γ)
    infections = β * u[1] * u[2] / N
    recoveries = γ * u[2]
    return [-infections, infections - recoveries, recoveries]
end

# One fourth-order Runge–Kutta step (chapter 15)
function take_step(u, h, β, γ)
    k1 = sir(u, β, γ)
    k2 = sir(u + h / 2 * k1, β, γ)
    k3 = sir(u + h / 2 * k2, β, γ)
    k4 = sir(u + h * k3, β, γ)
    return u + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
end

# The sick boys each day, starting with a single one
function simulate(β, γ, days)
    u = [N - 1.0, 1.0, 0.0]
    sick = Float64[]
    for d in 1:days
        u = take_step(u, 1.0, β, γ)
        push!(sick, u[2])
    end
    return sick
end

# Sum of the squared errors between the model and the data
error2(β, γ, data) = sum((simulate(β, γ, length(data)) .- data) .^ 2)

# Tries every pair (β, γ) and keeps the one with the smallest error
function fit(data, βs, γs)
    best = (Inf, 0.0, 0.0)
    for β in βs, γ in γs
        e = error2(β, γ, data)
        if e < best[1]
            best = (e, β, γ)
        end
    end
    return best
end

end
