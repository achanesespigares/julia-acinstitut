---
title: Tuples and dictionaries
subtitle: Data that goes together, and data you look up by name
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In an address book you don't look someone up by their position, “contact number 37”, but by their name: you go to the letter B and find Biel with his phone number. And each entry groups several pieces of data that go together (name, phone, email), even if they are of different types.

## The question

How do you store a few pieces of data of different types together? And how do you store a collection in which you look up each value by a **key**, such as the grade of `"Biel"`, instead of by its position?

## The idea

Two new structures:

- a **tuple** joins a few values, of any type, in parentheses: `("Ana", 9.0)`. If its fields have names, it is a **named tuple**: `(name = "Ana", grade = 9.0)`. Tuples **can't be changed**;
- a **dictionary**, `Dict`, stores **key => value** pairs: `Dict("Ana" => 9.0, "Biel" => 4.0)`. You look things up by the key, `grades["Biel"]`, and you can change it: add pairs, modify them or remove them.

:::{important} A dictionary has no order
A `Dict` stores each pair in the place given by a calculation on its key, the **hash**, and not in the order in which you put them in. When you go through it, the pairs come in an order that looks random, and that may change when you add more. If you need an order, sort them yourself: `sort(collect(keys(d)))`.
:::

## Building it

### 1 · Tuples: a few values together

:::{tip} Predict
A tuple looks like a vector. What will happen on the last line, which tries to change its first element?
:::

```{code-cell} julia
t = ("Ana", 9.0)
name = t[1]
grade = t[2]
n, x = t
len = length(t)
t[1] = "Eva"
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/07-tuples-and-dictionaries-1.json","config":{"etiqueta":"tuple","idea":"A tuple joins values of different types: here, a string and a number. You read it with indices, like a vector, and you can unpack it into several variables. But you can't change it.","letras":true,"titulo":"Together, but fixed"}}
```

You write a tuple in parentheses, with the values separated by commas. Unlike in a vector, each position can have its own type: the type of `t` is `Tuple{String, Float64}`, which says what is in each box.

You read it just like a vector, `t[1]` and `t[2]`, and you can **unpack** it into several variables with a single assignment: `n, x = t` leaves `"Ana"` in `n` and `9.0` in `x`. You had already seen this without knowing it: it is what `for (name, grade) in zip(…)` does, and what `extremes` returned in the chapter on functions.

The last line fails: ``MethodError: no method matching setindex!(::Tuple{String, Float64}, ::String, ::Int64)``. A tuple is **immutable**, like a string. That makes it light and fast, and it is the natural way to return several values from a function.

### 2 · Named tuples

:::{tip} Predict
Which is clearer, `student[2]` or `student.grade`? What will happen when you ask for a field that doesn't exist?
:::

```{code-cell} julia
student = (name = "Ana", grade = 9.0, year = 2)
n = student.grade
c = student[3]
passed = student.grade >= 5
student.age
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/07-tuples-and-dictionaries-2.json","config":{"etiqueta":"named tuple","idea":"A named tuple is a tuple whose boxes have names: you read them with a dot, student.grade. If the field doesn't exist, Julia tells you which ones there are.","letras":true,"titulo":"Each piece of data with its name"}}
```

In a named tuple each value has its own label, and you read it with a dot: `student.grade`. The code explains itself: you can understand `student.grade >= 5` without knowing which position the grade was in. Positions still work, `student[3]` is the year, but you no longer need them.

The viewer draws it as a card, with each field and its value. Its type, `@NamedTuple{name::String, grade::Float64, year::Int64}`, contains the names and the types of the three fields.

The last line asks for `student.age`, which doesn't exist, and Julia explains it: ``FieldError: type NamedTuple has no field `age`, available fields: `name`, `grade`, `year` ``. Like an ordinary tuple, a named tuple can't be modified.

### 3 · Dictionaries: looking things up by key

:::{tip} Predict
`grades["Biel"]` looks up Biel's grade. What do you think `grades["Dani"] = 6.0` will do, if Dani wasn't there? And `grades["Eva"]`?
:::

```{code-cell} julia
grades = Dict("Ana" => 9.0, "Biel" => 4.0, "Carla" => 7.5)
b = grades["Biel"]
grades["Dani"] = 6.0
grades["Biel"] = 5.0
found = haskey(grades, "Eva")
e = get(grades, "Eva", 0.0)
grades["Eva"]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/07-tuples-and-dictionaries-3.json","config":{"etiqueta":"Dict · key => value","idea":"A dictionary stores key => value pairs, and you look things up by the key. Assigning to a new key adds a pair; assigning to one that is already there changes its value. Asking for a key that isn't there is an error.","letras":true,"titulo":"Biel's grade"}}
```

`Dict("Ana" => 9.0, …)` creates a dictionary with three pairs. Each pair is a `Pair`, the same `=>` arrow you used with `replace`. The viewer draws the dictionary as a table with two columns, key and value.

`grades["Biel"]` looks up the key and gives `4.0`, without going through anything. You also write with square brackets: `grades["Dani"] = 6.0` **adds** a pair, because Dani wasn't there, and `grades["Biel"] = 5.0` **changes** the value of a key that already existed. A key can't be repeated.

There are two functions for asking without any risk: `haskey(grades, "Eva")` says whether the key is there, and `get(grades, "Eva", 0.0)` gives its value or, if it isn't there, the value you tell it, here 0.0. The last line asks for `grades["Eva"]` without a safety net, and Julia stops with ``KeyError: key "Eva" not found``.

Look at the order of the table: Ana, Carla, Biel; and after adding Dani, it is Ana, Dani, Carla, Biel. It is not the order in which they were written. The “In depth” section explains where it comes from.

### 4 · Going through a dictionary

```{code-cell} julia
grades = Dict("Ana" => 9.0, "Biel" => 4.0, "Carla" => 7.5, "Dani" => 6.0)
for (name, grade) in grades
    println(name, ": ", grade)
end
for name in sort(collect(keys(grades)))
    println(name, ": ", grades[name])
end
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/07-tuples-and-dictionaries-4.json","config":{"columnas":["name","grade"],"etiqueta":"for (k, v) in d","fila_en":"fin_iteracion","idea":"Going through a dictionary gives one pair on each pass, in the order in which Julia stores it internally. For a particular order, you sort the keys and go through them.","letras":true,"titulo":"In its order, or in yours"}}
```

`for (name, grade) in grades` gives one pair on each pass and unpacks it into two variables, as with `zip`. But the first loop prints Ana, Dani, Carla and Biel: the internal order of the dictionary.

The second loop puts them in order. `keys(grades)` gives the keys; `collect` puts them in a vector; `sort` sorts it alphabetically. You go through the sorted keys and, with each one, you look up its grade. This is how you get the contents of a dictionary in an order you can predict.

Besides `keys`, `values(grades)` gives the values (`sum(values(grades))` adds up all the grades) and `collect(grades)` gives a vector of pairs, which `sort` sorts by key.

### 5 · Counting with a dictionary

:::{tip} Predict
How many times does each word appear in `"the cat and the dog and the fish"`?
:::

```{code-cell} julia
text = "the cat and the dog and the fish"
counts = Dict{String, Int}()
for w in split(text)
    counts[w] = get(counts, w, 0) + 1
end
counts["the"]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/07-tuples-and-dictionaries-5.json","config":{"columnas":["w","counts[w]"],"etiqueta":"Dict{String, Int}()","fila_en":"fin_iteracion","idea":"For each word, get(counts, w, 0) gives the number of times it has already been seen, or 0 if it is new. You add 1 and store it. At the end, the dictionary has one pair for each different word.","letras":true,"titulo":"One counter per word"}}
```

This is the most typical use of a dictionary: **counting**. `Dict{String, Int}()` creates an empty dictionary and tells it what type its keys (`String`) and its values (`Int`) will be. That way Julia knows what to store even though there is nothing in it yet.

Inside the loop, `get(counts, w, 0)` gives the number of times the word has been seen, or 0 if this is the first. You add 1 and store it. The keys that `split` gives are `SubString` values, but when they are stored in a `Dict{String, Int}`, Julia converts them to `String`.

At the end, `the` appears 3 times, `and` 2, and `cat`, `dog` and `fish` once each. With a vector you would have to search for each word among the ones already seen; with a dictionary, each lookup is immediate.

::::{div}
:class: afondo
### 6 · How Julia stores a dictionary

A `Dict` is a **hash table**. Internally it has a row of slots, 16 once you put in the first pair. To place a key, Julia calculates its **hash**, a 64-bit number obtained by scrambling the bytes of the key:

```julia
hash("Ana")    # 0x179e8034246b78a7, which is 1701938670630303911
```

From that number it keeps the lowest 4 bits (there are 16 = 2⁴ slots), which give the slot: `Base.hashindex("Ana", 16)` gives `(8, 0x8b)`, slot 8. Biel goes to 15, Carla to 12 and Dani to 10. When it goes through the dictionary, Julia goes slot by slot, from 1 to 16. That is why you get Ana (8), Dani (10), Carla (12) and Biel (15).

If a slot is already taken, the key goes to the next free one. And when the table gets more than 2/3 full, Julia replaces it with a bigger one and places all the keys again: the order changes. Looking up a key means repeating the calculation and going straight to its slot. That is why it is immediate, whether the dictionary has 10 pairs or 10 million.

This has three consequences:

- **You can't rely on the order.** It depends on the hash, which may change from one version of Julia to another. If you need the order in which you put the pairs in, the OrderedCollections package has `OrderedDict`.
- **Keys shouldn't change.** If the key is a vector and you modify it, its hash changes, but it is still stored in the old slot. With `k = [1, 2]`, `d = Dict(k => "x")` and then `push!(k, 3)`, there is no longer any way to find it: neither `haskey(d, k)` nor `haskey(d, [1, 2])` gives `true`. That is why keys are usually strings, numbers or tuples, which don't change.
- **Two equal things have the same hash** (`0.0` and `-0.0` are an exception). Since `1 == 1.0`, `hash(1) == hash(1.0)`, and `Dict(1 => "a")[1.0]` finds the pair.

This book's lab reproduces Julia 1.13's hash and table, so that you see dictionaries in the same order as in Julia.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| Tuple | `("Ana", 9.0)` | `("Ana", 9.0)` | `list("Ana", 9.0)` |
| With names | `(name = "Ana", grade = 9.0)` | `namedtuple` | `list(name = "Ana", grade = 9.0)` |
| Dictionary | `Dict("Ana" => 9.0)` | `{"Ana": 9.0}` | `list(Ana = 9.0)` or an `environment` |
| Read a key | `d["Ana"]` | `d["Ana"]` | `d[["Ana"]]` |
| A key that isn't there | `KeyError` | `KeyError` | `NULL`, with no error |
| Order when you go through it | that of the hash table | insertion order | insertion order |

Python has kept the insertion order since version 3.7; Julia doesn't. And R's named lists are not hash tables: to look up a name, R goes through them from beginning to end.
:::

## Connections

- The `=>` pairs from the chapter on strings are the building blocks of dictionaries.
- A named tuple is almost a **type of your own**: several fields with names. In *Your own types* you will give the type a name and be able to define functions for it.
- A data table is, deep down, a named tuple of columns: `(name = [...], grade = [...])`. You will see it in *Data tables*.
- The hash and the table that rearranges itself come back in *Performance*, when we talk about how much each operation costs.

## What is still missing

The grades of a class fit in a vector, and the name-grade pairs in a dictionary. But a whole class's grades on several exams form a **table**: one row per student and one column per exam. How do you store a grid of numbers, add it up by rows or by columns, or multiply it? You need a structure with two indices: the **matrix**, in [Matrices](08-matrices.md).

## Exercises

1. **Swapping.** With `a, b = 1, 2`, swap the values of `a` and `b` in a single line, without a helper variable.

2. **A point.** Store the point (3, 4) as a named tuple, `point = (x = 3, y = 4)`, and calculate its distance to the origin with `point.x` and `point.y`.

3. **The groceries.** With `prices = Dict("bread" => 1.2, "milk" => 0.95, "eggs" => 2.5)` and `basket = ["bread", "eggs", "bread"]`, calculate how much the groceries cost.

4. **Turning it around.** With `d = Dict("a" => 1, "b" => 2)`, build the reversed dictionary, with the values as keys: `Dict(v => k for (k, v) in d)`. What do you get?

5. **Counting letters.** Count how many times each letter of `"banana"` appears, in a `Dict{Char, Int}`.

6. **Predict.** How many pairs does `d` have at the end?

   ```julia
   d = Dict("a" => 1)
   d2 = d
   d2["b"] = 2
   length(d)
   ```

::::{div}
:class: afondo
7. **Predicting the order.** Calculate `Base.hashindex(k, 16)` for `"Ana"`, `"Biel"`, `"Carla"` and `"Dani"`, and use those numbers to explain the order you get from `Dict("Ana" => 9.0, "Biel" => 4.0, "Carla" => 7.5, "Dani" => 6.0)`.

8. **A key that changes.** Run `k = [1, 2]`, `d = Dict(k => "x")`, `push!(k, 3)`. What do `haskey(d, k)`, `haskey(d, [1, 2])` and `collect(keys(d))` give? Why has the pair been lost, if it is still inside?
::::

## Answers

1. `a, b = b, a`. On the right the tuple `(2, 1)` is created, and it is unpacked on the left: `a` is 2 and `b` is 1.
2. `sqrt(point.x^2 + point.y^2)` gives `5.0`.
3. `sum(prices[p] for p in basket)` gives `4.9`: 1.2 + 2.5 + 1.2.
4. You get `Dict(2 => "b", 1 => "a")`. If two keys had the same value, turning the dictionary around would make one overwrite the other: a key can't be repeated.
5. With `l = Dict{Char, Int}()` and `for c in "banana"; l[c] = get(l, c, 0) + 1; end`, `l` is `Dict('b' => 1, 'n' => 2, 'a' => 3)`.
6. 2. `d2 = d` doesn't copy the dictionary: it is another name for the same one, as happened with vectors. For an independent copy, use `copy(d)`.

::::{div}
:class: afondo
7. The slots are Ana 8, Biel 15, Carla 12 and Dani 10. Julia goes through the table from slot 1 to slot 16, so the order is Ana, Dani, Carla, Biel.
8. `haskey(d, k)` gives `false`, `haskey(d, [1, 2])` gives `false` and `collect(keys(d))` gives `[[1, 2, 3]]`. The pair is in the slot that corresponded to the hash of `[1, 2]`. When it looks for `k`, which is now `[1, 2, 3]`, Julia goes to another slot. When it looks for `[1, 2]`, it goes to the right one, but the key it finds there is no longer equal to `[1, 2]`.
::::
