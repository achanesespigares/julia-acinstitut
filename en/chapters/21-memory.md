---
title: "Memory: copies and views"
subtitle: When two names are the same object, and when a slice doesn't copy anything
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

The question has kept coming up all through the book. In *Vectors and ranges*, `b = a` didn't copy the vector: it gave it a second name. In *Indexing, filters and the dot*, a slice such as `grades[2:4]` was a new vector. In *Functions*, `pass_all!(grades)` changed the vector outside, because the function received the same one. In *Your own types*, `other = biel` didn't create another card, and in *Data tables*, `class.grade` gave the column itself, without copying it. And the end of *Metaprogramming* left the last clue: `@view` promises slices that don't copy anything.

## The question

What does an assignment really do? How do you know whether two names are the same object or just two equal objects? What does `copy` copy, and what does it leave uncopied? And how can a slice of a vector not be a copy?

## The idea

A variable is a **label**, not a box. Vectors, matrices and cards live in memory, each in its own place, and a name only says which of them it points to. `b = a` sticks one more label on the same object. There are two very different ways of “changing” something: **sticking the label on another object** (`w = …`) or **changing the boxes of the object** (`w[1] = …`, `w .+= 1`, `push!(w, …)`). The first only affects that name; the second can be seen from all the names that point to the object.

`copy` makes a new object, but only one level deep: if there are other objects inside, the copy points to the same ones. `deepcopy` copies every level. And a **view** is an object with no boxes of its own: it is a window onto the boxes of another one.

:::{important} Two different questions
`a == b` asks whether they have the same values. `a === b` asks whether they are **the same object**. The viewers mark with “↔” the names that point to the same object, and with “view of” the windows onto the boxes of another one.
:::

## Building it

### 1 · Equal isn't the same

:::{tip} Predict
`c` is a copy of `a`. What will `c == a` give? And `c === a`, with three equals signs?
:::

```{code-cell} julia
a = [1, 2, 3]
b = a
b[1] = 100
a
a === b
c = copy(a)
c == a, c === a
c[2] = 0
a
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/21-memory-1.json","config":{"etiqueta":"== · ===","idea":"== compares the values; === asks whether they are the same object in memory. b = a gives the same vector another name, and copy(a) makes another vector with the same values: equal, but not the same one.","titulo":"Equal isn't the same"}}
```

You already know what the first three lines do: `b = a` doesn't copy, and `b[1] = 100` changes the vector that both names share. What is new is `===`. With two signs, `==`, Julia compares the **values**, box by box. With three, `===`, it asks something else: whether both names point to the **same object** in memory. `a === b` gives `true`, because they are two labels on the same vector.

`c = copy(a)` creates a new vector, with the same values. That is why `c == a` gives `true` and `c === a` gives `false`: they are equal, but they aren't the same one. The viewer doesn't link them with “↔”. And `c[2] = 0` changes `c`, but `a` stays as it was.

With numbers, the two questions give the same answer: `5 === 5` is `true`, because a number isn't an object that can be changed on the inside, and it makes no difference whether there is one or two.

### 2 · Sticking on a label or changing the boxes

:::{tip} Predict
`w = w .+ 10` and `w .+= 10` look like the same thing. Does `v` change with either of them?
:::

```{code-cell} julia
v = [1, 2, 3]
w = v
w = w .+ 10
v
w = v
w .+= 10
v
x = 5
y = x
y += 1
x
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/21-memory-2.json","config":{"etiqueta":"label · boxes","idea":"w = w .+ 10 calculates a new vector and sticks the label w on it: v knows nothing about it. w .+= 10 writes in the boxes of the vector that already has the label w, which is the one v has.","titulo":"Sticking on a label or changing the boxes"}}
```

With `w = v`, both names point to the same vector. But `w = w .+ 10` doesn't touch that vector: `w .+ 10` **calculates a new one**, `[11, 12, 13]`, and the `=` sticks the label `w` on it. `v` is still on the one from before, which hasn't changed, and the viewer no longer links them.

`w .+= 10` is something else. It is `w .= w .+ 10`, and the `.=` doesn't stick on any label: it **writes in the boxes** of the vector it already has. Since that vector is the one `v` has, `v` is now `[11, 12, 13]`. The difference between the two lines is a single dot, and that is why you should read it slowly: an `=` only sticks on a label; a `.=`, an index such as `w[1] =` or a function with `!` changes the object.

With numbers, `y += 1` is `y = y + 1`: it calculates a new number and sticks the label `y` on it. `x` is still 5. There is no way to change a number on the inside, so with numbers there are never any surprises.

### 3 · A copy one level deep

:::{tip} Predict
`dup` is a copy of `class`. If you change the absences of `dup[1]`, do those of `class[1]` change too?
:::

```{code-cell} julia
mutable struct Card
    name::String
    absences::Int
end
class = [Card("Ana", 0), Card("Biel", 2)]
dup = copy(class)
dup[1].absences = 5
class[1]
dup[2] = Card("Carla", 1)
class[2]
deep = deepcopy(class)
deep[1].absences = 0
class[1]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/21-memory-3.json","config":{"etiqueta":"copy · deepcopy","idea":"copy copies the vector, but not the cards it stores: the copy points to the same cards. deepcopy also copies everything that hangs from it.","titulo":"A copy one level deep"}}
```

Yes, they change: `class[1]` now has 5 absences too. `copy(class)` makes a new vector, but it doesn't copy the cards inside it. Each box of a vector of cards stores **which card it points to**, and that is what `copy` copies, the pointers. So `dup[1]` and `class[1]` are the same card, and the viewer marks it in each box with “↔”. This is a **shallow copy**, one level deep.

The vector is a different one, though. `dup[2] = Card("Carla", 1)` changes a box of `dup`, which now points to a new card, and `class[2]` is still Biel. Changing a box of the copied vector doesn't affect the original; changing, on the inside, something that both share does.

`deepcopy` copies every level: the vector and also each card. `deep[1]` is another Ana, with her own absences, and setting them to 0 doesn't change the Ana in `class`, who still has 5. With a vector of numbers you don't need it: numbers aren't objects that can be changed on the inside, and `copy` is enough.

### 4 · A slice copies, a view doesn't

:::{tip} Predict
`t = v[2:4]` and `w = @view v[2:4]` give the same three numbers. If you change their first box, does `v` change in either case?
:::

```{code-cell} julia
v = [10, 20, 30, 40, 50]
t = v[2:4]
t[1] = 0
v
w = @view v[2:4]
w[1] = 0
v
w
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/21-memory-4.json","config":{"etiqueta":"slice · view","idea":"v[2:4] copies the boxes into a new vector. @view v[2:4] doesn't copy anything: it is a window onto boxes 2, 3 and 4 of v, and writing in it means writing in v.","titulo":"A slice copies, a view doesn't"}}
```

`t = v[2:4]` is the slice from *Indexing, filters and the dot*: a **new** vector with a copy of boxes 2, 3 and 4. Changing `t[1]` doesn't touch `v`.

`w = @view v[2:4]` doesn't copy anything. A **view** is an object with no boxes of its own: it stores which vector it looks at (`parent(w)` is `v`) and which boxes belong to it. `w[1]` *is* `v[2]`, and writing `w[1] = 0` means writing in `v[2]`. The viewer draws `w` with its three boxes and, below each one, the box of `v` it really is.

Julia writes the view as what it is: `3-element view(::Vector{Int64}, 2:4) with eltype Int64`, “a view of a `Vector{Int64}` with the indices `2:4`”. Its type is `SubArray`, a slice that shares the boxes, just as the `SubString` in *Strings and characters* shared the bytes of the string. `@view` is a macro, like the ones in the previous chapter: it receives the code `v[2:4]` and changes it to `view(v, 2:4)`.

### 5 · What a function can change

:::{tip} Predict
`raise` and `raise!` do the same calculation. Which one changes `grades`? And which boxes does `raise!(@view grades[1:2])` change?
:::

```{code-cell} julia
function add_grade!(v, x)
    push!(v, x)
    return nothing
end
function raise(v)
    v = v .+ 1
    return v
end
function raise!(v)
    v .+= 1
    return nothing
end
grades = [5, 7, 4]
add_grade!(grades, 9)
raise(grades)
grades
raise!(@view grades[1:2])
grades
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/21-memory-5.json","config":{"etiqueta":"functions · views","idea":"The function receives the same object you pass it. If it is a view, what the function changes is the boxes of the vector outside.","titulo":"What a function can change"}}
```

A function receives **the same object** you pass it, as in *Functions*: inside `add_grade!`, `v` is another name for `grades`, and `push!` adds a 9 to it. `raise` does the same as the beginning of section 2: `v = v .+ 1` calculates a new vector and sticks the local label `v` on it. The function returns it, `[6, 8, 5, 10]`, and `grades` doesn't change. `raise!` uses `.+=`, which writes in the boxes of the vector it receives.

The last call doesn't pass it `grades` but a view of its first two boxes. Inside the function, `v` is that view (you see the call as `raise!(v = [5, 7])`), and `v .+= 1` writes in its boxes, which are those of `grades`. That is why `grades[1]` and `grades[2]` change, and nothing else. It is the way to let a function work on only part of a vector: the function doesn't have to know that it is a part, and you don't have to copy anything and then put it back.

If you passed it `grades[1:2]` instead of the view, the function would change a copy that nobody keeps, and `grades` would stay the same.

::::{div}
:class: afondo
### 6 · Memory, in depth

**`===` and `objectid`.** For objects that can be changed, `a === b` looks at whether they are the same object; `objectid(a)` gives a number that identifies the object, and it is the same for two names that point to it. For values that can't be changed (numbers, tuples, cards from a `struct` without `mutable`), `===` compares their content, bit by bit: two tuples `(1, 2)` are `===` even if they are written in different places, because there is no way to tell them apart.

**`ismutable`.** `ismutable(x)` says whether `x` is an object that can be changed on the inside: `true` for vectors, matrices, dictionaries and cards from a `mutable struct`; `false` for numbers, characters, tuples, ranges and ordinary structs. There are two surprises: `ismutable("hello")` gives `true`, because internally a string is an object in memory, even though Julia won't let you change it; and a view gives `false`, because what changes isn't the view but the vector it looks at.

**Views and performance.** A slice copies the boxes, and copying costs memory. With a vector of 10,000 numbers, `sum(v[2:end])` asks for about 80,000 bytes for the copy; `sum(@view v[2:end])` asks for none. You can measure it with `@allocated`, one of the measuring macros mentioned in *Performance*. `@views` in front of a function, a loop or a line turns all its slices into views in one go. Views don't always win: a view of scattered boxes, such as `view(v, [3, 1, 4])`, is slower to go through than a vector of its own, and if you are going to use the slice many times, it is sometimes worth copying it once.

**Other ways of sharing.** Many operations return an object that shares its boxes with another one, without copying them: `vec(A)`, `reshape(A, …)` and the transpose `A'` from *Matrices*; `class.grade` in *Data tables* (while `class[:, :grade]` copies); the `SubString` values from `split`; and `view(A, :, 2)`, a column of a matrix. For the opposite, copying without creating a new object, there is `copyto!(target, source)`, which writes the values of `source` in the boxes of `target`.

**And in the lab.** The five programs work in the lab, with the same steps as in Julia: `===`, `copy`, `deepcopy` (with shared cards too), `ismutable`, `parent` and views of a vector (with a range, `:`, a vector of indices or a filter) or of a row or a column of a matrix, with `view` or with `@view`. When there is something it can't do, it tells you so and sends you to the cloud: a view of another view, views with two dimensions or of a single box, and `@views`.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| `b = a`, and then `b[1] = 100` | `a` changes: it is the same vector | `a` changes: it is the same list | `a` doesn't change: R copies when you modify |
| Are they the same object? | `a === b` | `a is b` | you don't ask: `tracemem(a)` tells you when it is copied |
| A slice, `a[2:4]` | copies | copies (in a list) | copies |
| A slice without copying | `@view a[2:4]` | the slice of a NumPy array, `x[1:4]` | there isn't one |
| Copy one level and every level | `copy`, `deepcopy` | `copy.copy`, `copy.deepcopy` | not needed: everything is copied when modified |
| A function that changes what it receives | yes, by convention with `!` | yes | no: it changes a copy |

Julia and Python are very much alike: both pass labels, not copies, and both tell “equal” (`==`) from “the same one” (`===` and `is`). The difference is in the slices: in Python, the slice of a list copies, as in Julia, but the slice of a NumPy array is a view, like `@view`, and people who come from NumPy are surprised that in Julia `v[2:4]` copies. R follows another policy, **copy on modify**: two names can share a vector as long as nobody changes it, but as soon as one modifies it, R gives it its own copy. That is why in R a function never changes the vector outside. Checked with Python 3.13, NumPy 2.5 and R 4.3.3.
:::

## Connections

- `b = a` from *Vectors and ranges* and `other = biel` from *Your own types* are the same thing: one more label on the same object. `===` is the way to ask about it.
- The slices from *Indexing, filters and the dot* copy; the views in this chapter don't. The `.=` from that chapter is what writes in the boxes without sticking on new labels.
- The `!` convention from *Functions* warns you that a function changes the boxes it receives; with a view, you can choose which boxes you let it change.
- `vec`, `reshape` and `A'` from *Matrices*, `class.grade` from *Data tables* and the `SubString` from *Strings and characters* share the boxes of another object, like a view.
- `@allocated` measures what a view saves, and `@view`, like the macros in *Metaprogramming*, rewrites the code before running it.

## What is still missing

In section 4, if you write `w[4]`, the view has no fourth box and Julia stops with a `BoundsError`. And others have turned up all through the book: `MethodError`, `UndefVarError`, `InexactError`, `ArgumentError`. So far, each error has stopped the program. Can you **catch** an error and keep going? Can you throw one of your own, with a message that says what went wrong? And how do you check, with a program, that another program does what it should? That is Part V, which starts with *Errors and testing*.

## Exercises

1. **Another label.** Write `x = [1, 2]`, `y = x` and then `x = [3, 4]`. What is `y`? What does `x === y` give? Why isn't it like `x[1] = 3`?

2. **Equal or the same one.** With `a = [1, 2, 3]` and `b = copy(a)`, what do `a == b` and `a === b` give? Then `b[1] = 0`. What does `a == b` give now?

3. **One dot of difference.** With `v = [1, 2, 3]` and `w = v`, do `w .*= 2` and look at `v`. Then `w = w .* 2`. What are `v` and `w` at the end?

4. **A shallow copy.** With the `Card` from section 3, write `team = [Card("Ana", 0), Card("Biel", 1)]` and `c = copy(team)`. Change `c[2].absences = 3` and look at `team[2]`. Then `push!(c, Card("Carla", 0))`. How many cards do `team` and `c` have?

5. **A view with a step.** With `v = collect(1:6)`, write `w = @view v[2:2:6]` and `w .= 0`. What does `v` look like? Then `t = v[1:2]` and `t[1] = 99`. What is `v[1]`?

6. **Predict.** Define `function set_zero!(x) x[1] = 0; return nothing end` and `v = [5, 6, 7]`. What is left in `v` after `set_zero!(v[2:3])`? And after `set_zero!(@view v[2:3])`?

::::{div}
:class: afondo
7. **What a slice costs.** In the cloud or on your computer, define `s(v) = sum(v[2:end])` and `sv(v) = sum(@view v[2:end])`, and `z = collect(1:10_000)`. Call each one once and then measure `@allocated s(z)` and `@allocated sv(z)`. What do they give? Where does the first number come from?

8. **One box twice.** With `mutable struct Box n::Int end`, write `k = Box(1)`, `u = [k, k]` and `d = deepcopy(u)`. Change `d[1].n = 5`. What are `d[2].n` and `u[1].n`? What does `d[1] === d[2]` give?
::::

## Answers

1. `y` is still `[1, 2]`, and `x === y` gives `false`. `x = [3, 4]` creates a new vector and sticks the label `x` on it; `y` is still on the one from before. With `x[1] = 3`, on the other hand, a box of the vector they share would change, and `y` would see it.
2. `a == b` gives `true` and `a === b` gives `false`: the same values in two different vectors. After `b[1] = 0`, `a == b` gives `false`, and `a` is still `[1, 2, 3]`.
3. `w .*= 2` writes in the boxes of the vector that `v` has, which becomes `[2, 4, 6]`. `w = w .* 2` calculates a new vector, `[4, 8, 12]`, and sticks the label `w` on it. At the end, `v` is `[2, 4, 6]` and `w` is `[4, 8, 12]`.
4. `team[2]` is `Card("Biel", 3)`: `copy` copied the vector, not the cards, and `c[2]` is the same card as `team[2]`. After `push!`, `team` has 2 cards and `c` has 3: adding a box changes the vector `c`, which is a different one.
5. `v` ends up as `[1, 0, 3, 0, 5, 0]`: the view looks at boxes 2, 4 and 6, and `w .= 0` writes in them. `t` is a copy, so `t[1] = 99` doesn't touch `v`, and `v[1]` is still `1`.
6. After `set_zero!(v[2:3])`, `v` is still `[5, 6, 7]`: the function put a 0 in a copy that nobody keeps. After `set_zero!(@view v[2:3])`, `v` is `[5, 0, 7]`: the first box of the view is `v[2]`.

::::{div}
:class: afondo
7. `@allocated s(z)` gives about 80,000 bytes (80,072 with Julia 1.13), and `@allocated sv(z)` gives `0`. The slice `z[2:end]` is a new vector of 9,999 numbers of 8 bytes, 79,992 bytes, plus a few more for the vector's header. The view doesn't copy any. You call each function once first so that the measurement doesn't count the compilation, as in *Performance*.
8. `d[2].n` is `5` and `u[1].n` is `1`; `d[1] === d[2]` gives `true`. `deepcopy` copies the box only once and remembers that it has already copied it: since in `u` both boxes of the vector pointed to the same `Box`, in `d` both point to the same copy. The original doesn't change.
::::
