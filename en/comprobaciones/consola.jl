# consola.jl · ejecuta programas sin el grabador, como el REPL: cada línea del programa principal y, si no es una asignación ni
# una definición, su valor. Uso: julia --project=herramientas consola.jl entrada.json salida.json
using JSON, REPL, Random, DataFrames
ENV["GKSwstype"] = "100"
calla(e) = e isa Expr && (e.head in (:(=), :function, :struct, :macro, :module, :using, :import, :const, :abstract, :primitive, :export, :global, :local) ||
                          occursin(r"^([-+*/÷%^|&]|\.[-+*/÷^]?)?=$", string(e.head)) && !startswith(string(e.head), ".") || string(e.head) == ".=")
function corre(codigo; limpio = false)
    M = limpio ? Main : Module(:Main)
    limpio || Core.eval(M, :(eval(x) = Core.eval($M, x)))
    Random.seed!(1)
    f = tempname(); err = ""
    open(f, "w") do io
        redirect_stdout(io) do
            try
                for e in Meta.parseall(codigo; filename = "programa.jl").args
                    e isa LineNumberNode && continue
                    v = Core.eval(M, REPL.softscope(e))
                    calla(e) || v === nothing || Base.invokelatest(muestra, v, M)
                end
            catch x
                err = first(split(Base.invokelatest(sprint, showerror, x isa LoadError ? x.error : x), "\n"))
            end
            flush(stdout)
        end
    end
    lee(s) = replace(s, "Main.Main." => "")
    Dict("salida" => lee(read(f, String)), "error" => lee(err))
end
function muestra(v, M)
    nameof(typeof(v)) === :Plot && return
    v isa Function && return println(v, " (generic function with ", length(methods(v)), length(methods(v)) == 1 ? " method)" : " methods)")
    show(IOContext(stdout, :limit => true, :displaysize => (24, 80), :module => M), MIME"text/plain"(), v); println()
end
casos = JSON.parsefile(ARGS[1])
plots(c) = occursin(r"\busing\s+.*\bPlots\b", c["codigo"])
res = Dict{String,Any}()
# con «limpio», un solo programa, en el Main de verdad
length(casos) == 1 ? (res[casos[1]["nombre"]] = corre(casos[1]["codigo"]; limpio = true)) :
for c in vcat(filter(!plots, casos), filter(plots, casos)); res[c["nombre"]] = corre(c["codigo"]); end
write(ARGS[2], JSON.json(res))
