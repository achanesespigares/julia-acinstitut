# bloques.jl · ejecuta una lista de bloques de código como en el REPL. Uso: julia --project=herramientas bloques.jl entrada.json salida.json
# entrada: [{"codigo": …, "antes": [los programas del capítulo que van delante]}, …] · salida: [{"estado", "error", "salida"}, …]
using JSON, REPL, Random
ENV["GKSwstype"] = "100"
function corre(codigo, antes)
    M = Module(:Main)
    Core.eval(M, :(eval(x) = Core.eval($M, x)))
    f = tempname()
    estado, err = "bien", ""
    open(f, "w") do io
        redirect_stdout(io) do
            for a in antes, e in Meta.parseall(a).args
                e isa LineNumberNode || try Core.eval(M, REPL.softscope(e)) catch end
            end
            Random.seed!(1)
            print("\u0001")
            for e in Meta.parseall(codigo; filename = "bloque.jl").args
                e isa LineNumberNode && continue
                try
                    v = Core.eval(M, REPL.softscope(e))
                    if !(e isa Expr && e.head in (:(=), :function, :struct, :using, :import, :macro, :module, :const)) && v !== nothing
                        Base.invokelatest(show, IOContext(io, :limit => true), MIME"text/plain"(), v); println()
                    end
                catch x
                    estado = "error"; err = sprint(showerror, x)
                    break
                end
            end
            flush(stdout)
        end
    end
    Dict("estado" => estado, "error" => replace(err, "Main.Main." => ""), "salida" => replace(last(split(read(f, String), "\u0001")), "Main.Main." => ""))
end
res = map(JSON.parsefile(ARGS[1])) do b
    r = corre(b["codigo"], String[])
    # un ejercicio o un trozo que usa lo que definió un programa de antes en el capítulo
    startswith(r["error"], "UndefVarError") && (r = corre(b["codigo"], String.(b["antes"])))
    r
end
write(ARGS[2], JSON.json(res))
