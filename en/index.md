---
title: Mirar y ver · Julia
subtitle: how your code thinks
---

A book for learning Julia by watching how each program thinks: line by line, with its memory in view. (*Mirar y ver* is Spanish for “to look and to see”.) It is the third in the collection, after the [Python](https://python.antonychanes.com/en/) and [R](https://r.antonychanes.com/en/) books, and it is made with the same method. Each idea starts from an everyday situation, is built with code and is checked by watching it run.

Julia is a language designed for scientific computing: you write it almost like the math on the board, and it runs as fast as compiled languages. This book tells both sides: how you write it and why it is fast.

## One book, two routes

Like the IB programs, with their standard level and their higher level, this book has **two routes** that live side by side on the same pages.

- The **core route** is the one everyone follows: the idea with a worked example, the code shown step by step and the exercises. It works for class and for learning on your own.
- The **In depth** sections carry a black label. They explain how Julia works inside and how professionals work with it. You can skip them without losing the thread.

Choose your route here. The whole book remembers your choice, and you can change it whenever you like from any chapter.

```{anywidget} ./widgets/rutas.mjs
{}
```

## What is in it

The book is complete: five parts and two projects. Part I has five chapters: [Julia as a calculator](chapters/01-calculator.md), [Vectors and ranges](chapters/02-vectors.md), [Indexing, filters and the dot](chapters/03-indexing-and-filters.md), [Deciding and repeating](chapters/04-deciding-and-repeating.md) and [Functions](chapters/05-functions.md). Part II has another five: [Strings and characters](chapters/06-strings.md), [Tuples and dictionaries](chapters/07-tuples-and-dictionaries.md), [Matrices](chapters/08-matrices.md), [Your own types](chapters/09-your-own-types.md) and [Data tables](chapters/10-data-tables.md). Part III has six: [Linear algebra](chapters/11-linear-algebra.md), [Plots](chapters/12-plots.md), [Probability and simulation](chapters/13-probability.md), [Equations and optimization](chapters/14-equations-and-optimization.md), [Differential equations](chapters/15-differential-equations.md) and [Data and statistics](chapters/16-data-and-statistics.md). Part IV has five: [The type system](chapters/17-type-system.md), [Multiple dispatch](chapters/18-multiple-dispatch.md), [Performance](chapters/19-performance.md), [Metaprogramming](chapters/20-metaprogramming.md) and [Memory: copies and views](chapters/21-memory.md). And Part V has four: [Errors and testing](chapters/22-errors-and-testing.md), [Environments and packages](chapters/23-environments-and-packages.md), [Reactive notebooks with Pluto](chapters/24-pluto-notebooks.md) and [Parallelism](chapters/25-parallelism.md). Then come the two projects that put together everything before them: [The boarding school flu](chapters/26-flu-project.md), a real model, from fourteen numbers to the notebook, and [A differentiator for the classroom](chapters/27-derivative-project.md), a package that differentiates as we do in class and checks whether a student has got the derivative right. And in the [lab](chapters/lab.md) you can write your own Julia and watch it run step by step, right here, in the browser. The full plan:

| Part | Chapters |
|---|---|
| I · First steps with Julia | **Julia as a calculator** · **Vectors and ranges** · **Indexing, filters and the dot** · **Deciding and repeating** · **Functions** |
| II · Data structures | **Strings and characters** · **Tuples and dictionaries** · **Matrices** · **Your own types** · **Data tables** |
| III · Scientific computing | **Linear algebra** · **Plots** · **Probability and simulation** · **Equations and optimization** · **Differential equations** · **Data and statistics** |
| IV · Julia on the inside | **The type system** · **Multiple dispatch** · **Performance** · **Metaprogramming** · **Memory: copies and views** |
| V · Working like a professional | **Errors and testing** · **Environments and packages** · **Reactive notebooks with Pluto** · **Parallelism** |
| Projects | **The boarding school flu** · **A differentiator for the classroom** |

:::{note} How to cite this book
Chanes Espigares, A. (2026). *Mirar y ver · Julia · cómo piensa tu código* (version 0.1.0). AC Institut. [https://doi.org/10.5281/zenodo.25641582](https://zenodo.org/records/25641582)

That reference is for the original Spanish edition; you're reading its English translation. The version cited is stored on Zenodo and doesn't change. To recommend the book, use [https://doi.org/10.5281/zenodo.25641581](https://zenodo.org/records/25641581), which always leads to the latest one.
:::

:::{note} License
Text, diagrams, design and lab: [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.en) © Antonio Chanes Espigares. In addition, the example programs in the book and the lab may be freely copied, changed and shared for learning or teaching.
:::
