---
title: Your own types
subtitle: Giving your data a name and writing functions for it
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

In a school office, each student has a card: name, year and grade. All the cards have the same sections, in the same order, and nobody mistakes a student's card for an invoice or a schedule, even though all three are pieces of paper with data on them.

A program works with things like that too: students, accounts, points on a plane, shapes. So far you have kept them in tuples or in separate vectors. It works, but Julia doesn't know that a given tuple is a student, and it is up to you to remember what goes in each position.

## The question

Can I create my own data type, with its name and its fields, such as `Student`? Can I decide whether its data can be changed? And write functions that know how to work with it?

## The idea

You define a **type of your own** with `struct`, its name and its fields, each with its type:

```julia
struct Student
    name::String
    year::Int
    grade::Float64
end
```

It is a mold. You create the values by calling the type like a function, `Student("Ana", 2, 9.0)`, and you read their fields with a dot, `ana.grade`. You write functions for a type by putting it in the argument, `average(t::Transcript)`, and the same function can have a different **method** for each type.

:::{important} A struct can't be changed; a mutable struct can
By default, a value of your own type is **immutable**: once it is created, its fields don't change. If you need to change them, define it with `mutable struct`. That choice also changes what copying means: two names can point to the **same** mutable object, as happened with vectors.
:::

## Building it

### 1 · A card with a name

:::{tip} Predict
`Student` says that the grade is a `Float64`, and line 6 gives it the integer 9. What will Julia store in the field? And what will happen on the last line, which tries to change the grade?
:::

```{code-cell} julia
struct Student
    name::String
    year::Int
    grade::Float64
end
ana = Student("Ana", 2, 9)
n = ana.name
passed = ana.grade >= 5
t = typeof(ana)
ana.grade = 10.0
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/09-your-own-types-1.json","config":{"etiqueta":"struct","idea":"struct defines a new type, with its fields and the type of each one. You create the values by calling the type, Student(…), and you read the fields with a dot. A struct is immutable: its fields can't be changed.","titulo":"Ana's card"}}
```

The definition takes up five lines, but it is **a single statement**: from `struct` to `end`. After it runs, the type `Student` exists, but there are no students yet. The viewer draws it like any other variable, because the name `Student` points to that mold.

`Student("Ana", 2, 9)` creates a value of the type, giving a value to each field in the order in which they were defined. The integer 9 is stored as `9.0`: each field has its type, and Julia **converts** the value to the type of the field when it builds the object. If it couldn't, for example with a string where a number should go, it would give an error.

You read the fields with a dot, as in named tuples: `ana.name` is `"Ana"`, and you can understand `ana.grade >= 5` without knowing which position the grade is in. `typeof(ana)` gives `Student`: to Julia it is as real a type as `Int64` or `String`.

The last line fails with ``setfield!: immutable struct of type Student cannot be changed``. A `struct` is **immutable**: its fields can't be changed. If the grade changes, you create another student, `ana = Student("Ana", 2, 10.0)`.

### 2 · Cards that change: mutable struct

:::{tip} Predict
`other = biel` and then `other.absences = 5`. How many absences will `biel` have? Think about what happened with `b = a` and vectors.
:::

```{code-cell} julia
mutable struct Card
    name::String
    absences::Int
end
biel = Card("Biel", 0)
biel.absences += 1
other = biel
other.absences = 5
biel
biel.absences = 2.5
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/09-your-own-types-2.json","config":{"etiqueta":"mutable struct","idea":"You can change the fields of a mutable struct with =. Assigning it to another name doesn't copy it: both names point to the same object. Each field keeps its type: an Int won't accept a 2.5.","titulo":"Biel's absences"}}
```

With `mutable struct` you can change the fields: `biel.absences += 1` adds an absence, and the viewer marks the type as **mutable**.

`other = biel` doesn't create another card: it gives the same one **another name**, just like `b = a` with a vector. That is why, when you change `other.absences`, `biel.absences` changes too, and the console prints `Card("Biel", 5)`: this is how Julia writes a value of your own type, with its name and its fields in parentheses.

The last line tries to store 2.5 absences, and Julia stops with ``InexactError: Int64(2.5)``. The fact that the object is mutable lets you change the values of its fields, but not their types: `absences` is an `Int`, and 2.5 can't be converted into an integer without losing something.

### 3 · Functions for your type

:::{tip} Predict
`average` is written for a `Transcript`. What do you think will happen if you give it a vector of grades directly?
:::

```{code-cell} julia
struct Transcript
    name::String
    grades::Vector{Float64}
end
average(t::Transcript) = sum(t.grades) / length(t.grades)
function report(t::Transcript)
    m = average(t)
    return t.name * ": " * string(m)
end
ana = Transcript("Ana", [9.0, 6.5, 7.0])
m = average(ana)
text = report(ana)
average([9.0, 6.5])
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/09-your-own-types-3.json","config":{"etiqueta":"f(x::Type)","idea":"You write a function for a type by putting ::Type in its argument. Inside, you read the fields with a dot. If you call it with a value of another type, Julia doesn't run it: it has no method for it.","titulo":"Ana's transcript"}}
```

A field can be of any type, a vector included: each `Transcript` stores a name and a vector of grades.

`average(t::Transcript)` says that the function receives a `Transcript`. Inside, `t.grades` is the vector, and the average is calculated as usual: (9.0 + 6.5 + 7.0) / 3 = 7.5. `report` in turn uses `average`, and the viewer opens a frame for each call.

Writing the type of the argument has two advantages. Whoever reads the function knows what it expects. And Julia checks it: the last line calls `average` with a vector, not with a transcript, and it stops with ``MethodError: no method matching average(::Vector{Float64})``. The function exists, but it has no **method** for a vector.

### 4 · One name, several methods: multiple dispatch

:::{tip} Predict
There are two `area` functions, one for circles and another for rectangles. In the loop, how does Julia know which one to use on each pass?
:::

```{code-cell} julia
abstract type Shape end
struct Circle <: Shape
    r::Float64
end
struct Rectangle <: Shape
    base::Float64
    height::Float64
end
area(c::Circle) = π * c.r^2
area(r::Rectangle) = r.base * r.height
shapes = [Circle(1), Rectangle(2, 3)]
for s in shapes
    println(area(s))
end
total = sum(area.(shapes))
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/09-your-own-types-4.json","config":{"etiqueta":"multiple dispatch","idea":"area has two methods, one for each type of shape. On each call, Julia looks at the type of the arguments and chooses the matching method. An abstract type, Shape, groups the two.","titulo":"Areas of shapes"}}
```

`abstract type Shape end` creates an **abstract** type: it has no fields and you can't create plain shapes, but it is useful for grouping. `Circle <: Shape` says that a circle **is a** shape, and so is the rectangle. That is why the vector `shapes` is a `Vector{Shape}`: a vector of shapes, of any kind.

`area` is not two functions but one with **two methods**, and the viewer says so: “2 methods”. On each pass of the loop, Julia looks at the type of `s` and chooses the matching method: with the circle, π · 1² = 3.141592653589793; with the rectangle, 2 · 3 = 6.0. This is called **dispatch**: choosing the method by the type of the arguments.

The powerful part is that nobody has written an `if` that asks which shape it is. To add triangles, all you need is to define `struct Triangle <: Shape` and its method `area(t::Triangle)`, without touching what already works. And `area.(shapes)` applies `area` to each shape with the dot, so `total` is 9.141592653589793.

### 5 · A struct that stores a vector

:::{tip} Predict
`ana` is immutable, but one of its fields is a vector. Will `push!(ana.grades, 7.0)` work? Will the variable `grades` change too?
:::

```{code-cell} julia
struct Transcript
    name::String
    grades::Vector{Float64}
end
grades = [9.0, 6.5]
ana = Transcript("Ana", grades)
push!(ana.grades, 7.0)
grades
other = Transcript("Ana", [9.0, 6.5, 7.0])
equal = ana == other
ana.grades = [10.0]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/09-your-own-types-5.json","config":{"etiqueta":"immutable from the outside","idea":"An immutable struct won't let you change which vector its field points to, but the vector, which is mutable, can change internally. When it builds the object, Julia stores the same vector, without copying it.","titulo":"Immutable, but not completely"}}
```

When it builds `ana` with the variable `grades`, Julia doesn't copy the vector: the field `ana.grades` and the variable `grades` are the **same vector**, and the viewer links them with “↔”.

`push!(ana.grades, 7.0)` works, even though `ana` is immutable. What you can't change is the field, that is, **which** vector it stores. But the vector is mutable, and adding a grade to it changes it internally without changing the field. Since it is the same vector, `grades` now has three grades too. That is why the console prints the same vector twice: once because `push!` returns the changed vector, and again when you ask for `grades`.

`ana == other` gives `false`, even though both say the same thing. In a type of your own, `==` compares each field with `===`, “is it exactly the same one?”, and the two vectors have the same grades but are different objects. To compare by content, compare the fields: `ana.grades == other.grades` gives `true`.

The last line does try to change the field, to make it point to another vector, and Julia won't allow it: ``setfield!: immutable struct of type Transcript cannot be changed``.

::::{div}
:class: afondo
### 6 · How Julia stores a type of your own

An immutable struct whose fields are numbers, such as

```julia
struct Point
    x::Float64
    y::Float64
end
```

is a **bits** type (`isbitstype(Point)` gives `true`): a point is its two numbers and nothing else, `sizeof(Point)` gives 16 bytes. A `Vector{Point}` stores the points one after another, like a matrix with two rows: a thousand points take up 16,000 consecutive bytes. Since a point can't change, Julia can copy it, keep it in the processor's registers or put it inside a vector without worrying that someone might modify it from somewhere else.

With `mutable struct` things are different. Each object lives separately in memory and has an identity of its own, because two names can share it. A vector of a thousand mutable points stores a thousand **addresses**, of 8 bytes each (8,000 bytes), and each point is somewhere else. That is why Julia chooses immutability by default: it is faster and safer, and it is almost always enough.

Two more tools for your types:

- **A constructor that checks.** Inside the `struct` you can write a function with the name of the type that checks the data before creating the value with `new`:

  ```julia
  struct Student
      name::String
      year::Int
      grade::Float64
      function Student(name, year, grade)
          0 <= grade <= 10 || error("the grade must be between 0 and 10")
          new(name, year, grade)
      end
  end
  ```

  In a new session, `Student("Ana", 2, 11)` stops with “the grade must be between 0 and 10”: there can't be a student with an impossible grade. (If `Student` is already defined as in section 1, Julia keeps the old constructor too, and `Student("Ana", 2, 11.0)` gets through.)
- **Writing it your way.** `Base.show(io::IO, a::Student) = print(io, a.name, " (year ", a.year, "): ", a.grade)` adds a method to `show`, the function Julia uses to write values. From that moment on, a student is written as `Ana (year 2): 9.0`. It is multiple dispatch again: you teach one of Julia's functions to work with your type.

Julia's own types are made like this. A range `1:10` is a struct with two fields (`fieldnames(UnitRange)` gives `(:start, :stop)`), and a `Dict` is a struct with its vectors of keys, values and slots. Your types are not second-class: Julia treats them just like its own.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R (S3) |
|---|---|---|---|
| Define | `struct Student … end` | `@dataclass` `class Student:` | a list with `class = "student"` |
| Create | `Student("Ana", 2, 9.0)` | `Student("Ana", 2, 9.0)` | `structure(list(…), class = "student")` |
| Read a field | `a.grade` | `a.grade` | `a$grade` |
| By default | immutable | mutable | copied when you change it |
| Methods | outside the type: `average(a::Student)` | inside the class: `a.average()` | generic functions: `print.student` |
| The method is chosen by | the type of **all** the arguments | that of the object, `self` | the class of the first argument |

In Python and in R, the method is chosen by a single object; in Julia, by all the arguments at once. That is why it is called **multiple** dispatch, and it is the idea the whole language rests on.
:::

## Connections

- A named tuple from *Tuples and dictionaries* is almost a struct without a name: `(name = "Ana", grade = 9.0)` has fields, but not a type of its own to write methods for.
- `other = biel` with a mutable object is the same as `b = a` with a vector: two names for the same object.
- The `::Transcript` annotation on the arguments is the same one that, in *Functions*, let a function have several methods.
- In Part IV, *The type system* and *Multiple dispatch* explain Julia's tree of types and how it chooses the most specific method.

## What is still missing

A vector of `Student` holds the whole class, but every question calls for a loop or a comprehension: the average of the second-year students, the five best grades, how many pass in each year. And real data isn't typed in by hand: it comes in a spreadsheet or in a CSV file. You need a table with named columns that you can filter, sort and group: a *DataFrame*, in [Data tables](10-data-tables.md).

## Exercises

1. **Distance.** Define `struct Point` with two fields, `x::Float64` and `y::Float64`, and a function `distance(p::Point, q::Point)`. What does `distance(Point(0, 0), Point(3, 4))` give?

2. **A counter.** Define `mutable struct Counter` with a field `n::Int`, and a function `add!(c::Counter)` that adds 1 to it. Create `c = Counter(0)` and call `add!(c)` three times. What is `c`? Why does the name have a `!`?

3. **Triangles.** Add to the shapes example a type `Triangle <: Shape`, with `base` and `height`, and its method of `area`. What does `sum(area.(shapes))` give with `shapes = [Circle(1), Rectangle(2, 3), Triangle(4, 5)]`?

4. **Equal or not.** What do `Point(1, 2) == Point(1, 2)` and, with `mutable struct PointM` with the same fields, `PointM(1, 2) == PointM(1, 2)` give? Explain the difference.

5. **The class.** With `class = [Student("Ana", 2, 9.0), Student("Biel", 1, 4.5), Student("Carla", 2, 7.5)]`, use a comprehension to get the names of the students who passed, and calculate the average grade of the class.

6. **Predict.** What is `cards[1].absences` at the end?

   ```julia
   cards = [Card("Ana", 0), Card("Biel", 0)]
   f = cards[1]
   f.absences = 4
   cards[1].absences
   ```

::::{div}
:class: afondo
7. **How much space it takes up.** Compare `sizeof([Point(i, i) for i in 1:1000])` with the same thing for `PointM`, the mutable version. Explain the difference by looking at what each vector stores.

8. **An impossible grade.** In a new session, write the constructor that checks the grade from the “In depth” section and try `Student("Ana", 2, 11)` and `Student("Ana", 2, 9)`. What does Julia print in each case?
::::

## Answers

1. `distance(p::Point, q::Point) = sqrt((p.x - q.x)^2 + (p.y - q.y)^2)`. `distance(Point(0, 0), Point(3, 4))` gives `5.0`. The integers 0, 3 and 4 are converted to `Float64` when the points are built.
2. With `function add!(c::Counter); c.n += 1; end`, after three calls `c` is `Counter(3)`. The `!` warns, by convention, that the function changes its argument: here it changes the counter's field `n`.
3. With `area(t::Triangle) = t.base * t.height / 2`, `area.(shapes)` gives `[3.141592653589793, 6.0, 10.0]` and the sum is `19.141592653589793`. You don't need to touch the other methods.
4. `Point(1, 2) == Point(1, 2)` gives `true`: both are immutable and have the same fields, so they are the same value. `PointM(1, 2) == PointM(1, 2)` gives `false`: each mutable one is an object with an identity of its own, and `==` (which in a type of your own is `===`) asks whether they are the same object.
5. `[a.name for a in class if a.grade >= 5]` gives `["Ana", "Carla"]`, and `sum(a.grade for a in class) / length(class)` gives `7.0`.
6. `4`. `cards[1]` doesn't give a copy: it gives the same card that is in the vector, and `f` is another name for it. Changing `f.absences` changes the card in the vector.

::::{div}
:class: afondo
7. The vector of `Point` takes up 16,000 bytes: it stores the thousand points one after another, 16 bytes each. The one of `PointM` takes up 8,000: it stores a thousand addresses of 8 bytes, and the points are in another part of memory (`sizeof` doesn't count them).
8. `Student("Ana", 2, 11)` stops with the error “the grade must be between 0 and 10”. `Student("Ana", 2, 9)` works and prints `Student("Ana", 2, 9.0)`: `new` converts the 9 into `9.0`, like the ordinary constructor.
::::
