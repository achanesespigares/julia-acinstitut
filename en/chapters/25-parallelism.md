---
title: Parallelism
subtitle: Splitting up the work among several cores, and why two threads that write to the same place overwrite each other
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

All the programs in the book do one thing after another. But your computer has several **cores**, and each one can do calculations while the others do different ones. The end of *Reactive notebooks with Pluto* raised this with a notebook's graph: if two cells don't depend on each other, nothing forces you to calculate them one after the other. This chapter teaches you how to split up a job among several cores, and the trap that appears when the pieces aren't independent.

## The question

How do you split up a job so that several cores do it at the same time? If two of them add to the same variable, what can go wrong? Why does a bug like that show up sometimes and not others? How do you avoid it? And does a sum done in parallel give exactly the same as an ordinary sum?

## The idea

A parallel program splits its work among **threads**: sequences of steps that the computer runs at the same time, each one on a core. It works well when the pieces are **independent**: each thread works with its own data, and at the end the results are put together.

The danger comes when two threads **write to the same place**. Adding 1 to a variable is two steps, reading it and writing it, and if another thread slips in between the two, one of the additions is lost. This is a **race condition**. The result depends on the order in which the threads' steps are interleaved, and that order isn't decided by your program, but by the computer, and it changes from one time to the next.

:::{important} What you can see and what you can't
Real threads can't be repeated in the viewer: the order of their steps and the time they take change every time. So the viewers **simulate two threads step by step**, with the order written in a vector, `order`, that you can change. That way you can see, the same every time, what happens only sometimes on a computer. Real threads are in the “In depth” section, with what they gave on the test computer.
:::

## Building it

### 1 · Splitting up the work

:::{tip} Predict
`chunks(100, 4)` splits the numbers from 1 to 100 into four chunks. What will each one add up to? And what happens with `chunks(10, 3)`, if 10 can't be split into three equal parts?
:::

```{code-cell} julia
function chunks(n, k)
    t = cld(n, k)
    return [i:min(i + t - 1, n) for i in 1:t:n]
end
parts = chunks(100, 4)
partials = [sum(r) for r in parts]
sum(partials)
chunks(10, 3)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/25-parallelism-1.json","config":{"etiqueta":"chunks · partial sums","idea":"To split up a job among several cores, you divide it into chunks that don't depend on one another. Each core does its own, and at the end the results are put together.","titulo":"Splitting up the work"}}
```

`chunks(n, k)` splits the numbers from 1 to `n` into `k` consecutive ranges (sometimes fewer: `chunks(5, 4)` gives three). `cld(n, k)` is integer division **rounding up** (short for *ceiling division*): with `cld(100, 4)`, each chunk has 25 numbers; with `cld(10, 3)`, 4. The comprehension starts a chunk every `t` numbers, `1:t:n`, and `min(i + t - 1, n)` cuts the last one so that it doesn't go past `n`. That is why `chunks(10, 3)` gives `[1:4, 5:8, 9:10]`: the last chunk is shorter. `parts` is a vector of ranges, `Vector{UnitRange{Int64}}`.

Each chunk is added up separately: `partials` is `[325, 950, 1575, 2200]`, and its sum is `5050`, the same as always. The important thing is that no chunk needs the others. With four cores, each one would add up its chunk at the same time as the others, and only the last line, putting the four results together, would have to wait for all of them to finish. Here the viewer adds them up one after another; in the “In depth” section, Julia really does split them between two cores.

### 2 · The race

:::{tip} Predict
Two threads add 1 to `total`, which starts at 0. Each one takes two steps: reading `total` and writing what it read plus 1. If the order is `[1, 1, 2, 2]`, thread 1 takes its two steps and then thread 2 does. What about `[1, 2, 1, 2]`?
:::

```{code-cell} julia
function execute(order)
    total = 0
    value_read = [0, 0]
    has_read = [false, false]
    for h in order
        if !has_read[h]
            value_read[h] = total
            has_read[h] = true
        else
            total = value_read[h] + 1
            has_read[h] = false
        end
    end
    return total
end
execute([1, 1, 2, 2])
execute([1, 2, 1, 2])
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/25-parallelism-2.json","config":{"etiqueta":"read · write · race","idea":"Adding 1 to a variable is two steps: reading it and writing it. If two threads are interleaved between those steps, one overwrites the other and an addition is lost.","titulo":"The race"}}
```

`execute` simulates two threads that do the same thing, `total += 1`, on a variable they share. For a processor, that line isn't a single step: it has to **read** `total`, add 1 to it separately and **write** the result. Each thread stores in `value_read[h]` what it read, and `has_read[h]` says whether its next step is to write. `order` plays the part of the **scheduler**, the piece of the system that decides which thread moves forward at each moment: on each pass of the loop, thread `h` takes one step.

With `[1, 1, 2, 2]`, thread 1 reads 0 and writes 1, and then thread 2 reads 1 and writes 2: the total is 2, the right one. With `[1, 2, 1, 2]`, both read 0 before anybody writes; thread 1 writes 1, and thread 2 **also** writes 1, because that is what it calculated with the 0 it read. The total is 1: thread 1's addition has been lost, overwritten by thread 2's.

Neither of the two threads has done anything wrong: each one has read, added and written. What went wrong is that they shared `total`. And the same program gives 2 or 1 depending on the order, which on a computer nobody writes.

### 3 · Every interleaving

:::{tip} Predict
Each thread takes two steps. In how many ways can the four be interleaved? In how many of them is an addition lost?
:::

```{code-cell} julia
function interleave(a, b)
    a == 0 && return [fill(2, b)]
    b == 0 && return [fill(1, a)]
    with1 = [[1; o] for o in interleave(a - 1, b)]
    with2 = [[2; o] for o in interleave(a, b - 1)]
    return [with1; with2]
end
orders = interleave(2, 2)
lost = count(o -> o[1] != o[2], orders)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/25-parallelism-3.json","config":{"etiqueta":"interleavings · recursion","idea":"The result depends on how the steps are interleaved, and the program doesn't decide that. Counting them all shows why a bug like this shows up sometimes and not others.","titulo":"Every interleaving"}}
```

`interleave(a, b)` gives every way of interleaving `a` steps of thread 1 with `b` steps of thread 2, as vectors of ones and twos. It is recursive. If one thread has no steps left, there is only one way: the other one's steps, in a row (`fill(2, b)` is a vector of `b` twos). If not, the first step belongs to thread 1 or to thread 2: `with1` puts a 1 in front (`[1; o]`) of each way of interleaving what is left, and `with2` puts a 2. `[with1; with2]` joins the two lists. With two steps each there are 6 orders, from `[1, 1, 2, 2]` to `[2, 2, 1, 1]`.

In which of them is an addition lost? The first step of any order is a read, by the thread that starts. If the second step belongs to the **other** thread, it is a read as well, and both have read before anybody writes: an addition is lost, as with `[1, 2, 1, 2]`. If it belongs to the **same** thread, that thread writes before the other one reads, and all goes well. `count(o -> o[1] != o[2], orders)` counts the ones in the first case: 4 out of 6.

On a computer, the orders don't all happen equally often. Reading and writing are less than a millionth of a second apart, and a thread almost always does them together: the bug may show up once in a thousand runs, or only with more cores, or only when the computer is busy. That is why a parallelism bug is one of the hardest to find: the program passes the tests, and fails later. And the number of orders grows very fast: with three steps per thread there are already 20, and with two threads that add 1000 times each, the number of orders has 1203 digits. Nobody can try them all.

### 4 · Each thread in its own box

:::{tip} Predict
Now each thread adds in its own box, `partial[h]`, and at the end they are put together. What does it give with the order that lost an addition before?
:::

```{code-cell} julia
function execute(order)
    partial = [0, 0]
    value_read = [0, 0]
    has_read = [false, false]
    for h in order
        if !has_read[h]
            value_read[h] = partial[h]
            has_read[h] = true
        else
            partial[h] = value_read[h] + 1
            has_read[h] = false
        end
    end
    return sum(partial)
end
execute([1, 1, 2, 2])
execute([1, 2, 1, 2])
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/25-parallelism-4.json","config":{"etiqueta":"one box per thread","idea":"If each thread writes only in its own box, nobody overwrites anybody: it doesn't matter how they are interleaved. The boxes are put together at the end, when they have all finished.","titulo":"Each thread in its own box"}}
```

The only difference from section 2 is where it reads and writes: thread `h` uses only `partial[h]`. With `[1, 2, 1, 2]`, both read before writing, as before, but each one reads **its own** box, and nobody writes in the other one's box. Both orders give 2, and so do the other four (that is exercise 4).

It is the simplest and fastest way to avoid a race: **don't share what you write**. It is the same thing section 1 did: each chunk had its partial sum, in its own box of `partials`, and only at the end, with all the threads finished, were they put together. When you can't avoid writing to the same place, Julia has two more tools, **atomic operations** and **locks**, which are in the “In depth” section.

### 5 · Decimals in another order

:::{tip} Predict
`v` has eight decimals, from 0.1 to 0.8, which add up to 3.6. Will `sum(v)` give exactly 3.6? What about adding in two chunks, or in four?
:::

```{code-cell} julia
function chunks(n, k)
    t = cld(n, k)
    return [i:min(i + t - 1, n) for i in 1:t:n]
end
v = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
sum(v)
for k in [2, 4]
    partials = [sum(v[r]) for r in chunks(8, k)]
    println(k, " chunks: ", partials, " → ", sum(partials))
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/25-parallelism-5.json","config":{"etiqueta":"decimals · order of the sum","idea":"With decimals, adding in another order can change the last digit. Splitting a sum into chunks is adding in another order.","titulo":"Decimals in another order"}}
```

With integers, the order of a sum never matters: section 1 gives 5050 however you split it up. With decimals, it does. As in *Julia as a calculator*, `0.1`, `0.2`, `0.3`… aren't stored exactly, and each addition rounds its result to the nearest `Float64`. Adding from left to right, the rounding errors build up in one way, and `sum(v)` gives `3.5999999999999996`. In two chunks, `1.0` and `2.6`, the rounding errors are different, and the total is `3.6`. In four, it is `3.6` as well, even though the first chunk, `0.1 + 0.2`, is already the usual `0.30000000000000004`.

So a sum of decimals done in parallel may not give **exactly** the same as the ordinary one, and neither of the two is wrong: both are within a millionth of a millionth of 3.6. That is why results with decimals are compared with `≈`, as in *Errors and testing*, and not with `==`. And that is why, as you saw in *Probability and simulation* and in *Data and statistics*, with 16 or more decimal numbers, Julia's own `sum` no longer adds from left to right: it adds in an order that depends on the processor, to go faster.

::::{div}
:class: afondo
### 6 · Parallelism, in depth

**Starting Julia with several threads.** Julia starts with one thread for your programs and another one for the console. On the test computer, with 2 cores and Julia 1.13.4, `Threads.nthreads()` gave 1. To have more, you start it with `julia -t 4` (four threads) or with `julia -t auto`, which chooses according to the cores (here, 2). The environment variable `JULIA_NUM_THREADS` works too; if you have both, `-t` wins.

**`Threads.@threads`.** In front of a `for`, it divides the passes among the threads, like `chunks`, and waits for all of them to finish:

```julia
counter = 0
Threads.@threads for i in 1:1_000_000
    global counter += 1
end
counter
```

With two threads, in five runs, `counter` ended up at 502,257, 500,034, 506,013, 596,332 and 500,000: almost half of the additions were lost, and the number was different each time. It is the race from section 2, for real. With the same count in a box of a vector, `total[1] += 1`, and the loop inside a function, it was right all five times, because the compiler, on its own, merged each thread's additions into one. But you can't rely on that (typed directly in the console, the same loop loses additions too): Julia's manual warns that, with races, Julia isn't memory safe. The documentation of `@threads` gives the rule: write only to what the passes don't share, unless you use a lock or an atomic operation.

**Atomic operations.** `t = Threads.Atomic{Int}(0)` is an integer that can be changed from several threads at the same time without races: `Threads.atomic_add!(t, 1)` reads, adds and writes in a single step that nobody can interrupt, and `t[]` gives its value. With the million additions it gave 1,000,000, in 5.6 milliseconds.

**Locks.** A `ReentrantLock` lets one thread through at a time: `lock(l) do … end` waits until the lock is free, locks it, does what is inside and unlocks it. It works for any piece of code, not only for adding. It gave 1,000,000 as well, but it took 25 milliseconds, more than four times as long as the atomic one: the threads spend their time waiting for each other.

**Tasks with `Threads.@spawn`.** `Threads.@spawn expression` starts calculating the expression in another thread and immediately returns a **task** (a `Task`); `fetch(task)` waits for it to finish and gives its result. With `chunks`, the parallel sum is the one from section 1:

```julia
f(x) = sin(x)^2
function sum_threads(n, k)
    tasks = [Threads.@spawn sum(f, r) for r in chunks(n, k)]
    return sum(fetch.(tasks))
end
```

With `n` = 10⁸, `sum(f, 1:n)` took 3.18 seconds, and `sum_threads(n, 2)` with two threads took 1.63: 1.95 times as fast, almost the maximum with two cores. And it gave the same, `5.000000054266386e7`, although that is luck: because of section 5, the last digit could have changed. The smaller the work in each chunk, the less you gain, because splitting up and putting together has a cost too.

**Several processes with `Distributed`.** Threads share memory; **processes** don't: each one is a separate Julia, and they send each other the data. They are slower at talking to each other, but they let you split up the work among several computers. `using Distributed; addprocs(2)` starts two more processes (`workers()` gave `[2, 3]`), `@everywhere f(x) = x^2` defines `f` in all of them, `pmap(f, 1:5)` gave `[1, 4, 9, 16, 25]`, and `@distributed (+) for i in 1:100; i; end` gave 5050.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia, because the threads are simulated. When there is something it can't do, it tells you so and sends you to the cloud: `Threads`, `@threads`, `@spawn`, `Distributed` and anything that depends on how many cores the computer has.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Threads for calculating | `Threads.@threads`, `Threads.@spawn` | `threading`, but with the GIL only one calculates at a time | there are no threads in R code |
| Several processes | `Distributed`: `addprocs`, `pmap` | `multiprocessing`: `Pool` | `parallel`: `mclapply`, `parLapply` |
| Adding without races | `Threads.Atomic`, `ReentrantLock` | `threading.Lock` | — (processes don't share memory) |
| Starting up | `julia -t auto` | as usual | as usual |

On the test computer, with the same sum of `sin(i)^2` for four million numbers: in Python 3.13.18, which has the GIL (a global lock that lets only one thread run Python code at a time), a loop took 0.40 seconds, two threads 0.41 (nothing gained) and two processes with `multiprocessing` 0.33 (starting the processes has a cost too). There are versions of Python without the GIL, but this isn't one of them: `sys._is_gil_enabled()` gave `True`. In R 4.3.3, with forty million numbers, `sum(sin(r)^2)` took 0.95 seconds and `mclapply` with two processes took 0.36; `mclapply` copies the R process, so on Windows it only works with one core.
:::

## Connections

- `chunks` and the partial sums are the idea from *Reactive notebooks with Pluto*: things that don't depend on each other can be calculated at the same time.
- `cld` is an integer division, like `÷` in *Julia as a calculator*, but rounding up.
- `interleave` is recursive and returns a vector of vectors, like the graphs in *Reactive notebooks with Pluto*, and uses `cond && return x`.
- Two threads writing to the same variable is *Memory: copies and views* taken to the extreme: two names, or two threads, that touch the same boxes.
- The decimals that change with the order are the ones from *Julia as a calculator*, and comparing with `≈`, the advice from *Errors and testing*.
- Measuring what you gain is *Performance*: you can't do it in the browser, and the times are in the text.

## What is still missing

This chapter ends Part V, and with it the journey through Julia: numbers, vectors and tables, scientific computing, how Julia works inside and how you really work with it, with tests, packages, notebooks and several cores. But each chapter taught one thing at a time, with small data. A real program puts them all together: it reads data from a file, stores it in a table, analyzes it with tested functions, plots it, and perhaps splits the work among several cores. That is what is left: the **projects**.

## Exercises

1. **Other chunks.** What does `chunks(10, 4)` give? What does each chunk add up to? Why is the last one so short?

2. **More orders.** With the `execute` from section 2, what do `execute([2, 1, 2, 1])` and `execute([2, 2, 1, 1])` give?

3. **The ones that lose.** What are the 4 orders in `interleave(2, 2)` in which an addition is lost? Check with the `execute` from section 2 that they all give 1.

4. **All the orders.** With the `execute` from section 4 and the `interleave` from section 3, calculate `[execute(o) for o in interleave(2, 2)]`. Is there any that loses an addition?

5. **Counting orders.** What do `interleave(1, 1)` and `length(interleave(3, 3))` give?

6. **Three decimals.** With `v = [0.1, 0.2, 0.3]`, what do `sum(v)` and `0.1 + (0.2 + 0.3)` give? And the sum in `chunks(3, 2)`? How would you check that a parallel sum of `v` is right?

::::{div}
:class: afondo
7. **The real race.** Start Julia with `julia -t auto`, check how many threads you have with `Threads.nthreads()` and run the `counter` loop from the “In depth” section several times. What do you get? Fix it with a `Threads.Atomic{Int}`.

8. **Measuring what you gain.** Write `sum_threads` from the “In depth” section and measure with `@elapsed` how long it takes with `n = 10^8` compared with `sum(f, 1:n)`. How many times as fast is it with your cores? And with `n = 1000`?
::::

## Answers

1. `[1:3, 4:6, 7:9, 10:10]`, which add up to 6, 15, 24 and 10. `cld(10, 4)` is 3, so each chunk has 3 numbers, and only the 10 is left for the last one. With threads, the last one would finish long before the others: when you really split up work, it is best for the chunks to be similar.
2. `execute([2, 1, 2, 1])` gives 1: both read 0 before anybody writes, like `[1, 2, 1, 2]` with the threads swapped. `execute([2, 2, 1, 1])` gives 2: thread 2 finishes before thread 1 starts.
3. `[1, 2, 1, 2]`, `[1, 2, 2, 1]`, `[2, 1, 1, 2]` and `[2, 1, 2, 1]`: the ones whose second step belongs to a different thread from the first. With the `execute` from section 2, `[execute(o) for o in interleave(2, 2)]` gives `[2, 1, 1, 1, 1, 2]`: only the first and the last come out right.
4. `[2, 2, 2, 2, 2, 2]`: none of them loses an addition, because each thread writes only in its own box. To try it in the lab you have to write the `interleave` from section 3 and the `execute` from section 4 in the same program.
5. `interleave(1, 1)` is `[[1, 2], [2, 1]]`, and `length(interleave(3, 3))` is 20. In general, with `a` and `b` steps there are `binomial(a + b, a)` orders: out of the `a + b` steps, you choose which ones belong to thread 1.
6. `sum(v)` gives `0.6000000000000001` and `0.1 + (0.2 + 0.3)` gives `0.6`. `chunks(3, 2)` is `[1:2, 3:3]`, with partial sums `[0.30000000000000004, 0.3]`, which add up to `0.6000000000000001`: here it matches `sum(v)`, because the chunks add in the same order. To check it, `≈`: `sum(v) ≈ 0.6` is `true`, whatever the order.

::::{div}
:class: afondo
7. With more than one thread, you get a number smaller than 1,000,000, usually a different one each time (on the test computer, with 2 threads, around 500,000). With `t = Threads.Atomic{Int}(0)` and `Threads.atomic_add!(t, 1)` inside the loop, `t[]` always gives 1,000,000. If `Threads.nthreads()` gives 1, there is no race: you have to start Julia with `-t`.
8. With 2 cores, on the test computer, about 1.95 times as fast (3.18 seconds compared with 1.63); with more cores, more, although never as many times as there are cores, because splitting up and putting together has a cost too. With `n = 1000`, the version with threads is slower (on the test computer, 27 millionths of a second compared with 13): the work in each chunk is so small that creating the tasks costs more than doing the sums. The exact numbers depend on your computer.
::::
