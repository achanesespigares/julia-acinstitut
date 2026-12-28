---
title: How to read this book
---

Every chapter follows the same path, that of the genetic-constructive method:

1. An everyday **starting point**.
2. The **question** that makes it general.
3. The smallest **idea** that holds it up.
4. **Building it** with code.
5. The **connections** with other topics.
6. **What is still missing**: something the chapter leaves open, which leads to the next one.

## The two routes

Whatever isn't essential goes in sections marked **In depth**, with a black label and a line down the left side. If you follow the core route, you can hide them with the switch at the beginning of each chapter. That way, what you read never skips a step.

```{anywidget} ../widgets/rutas.mjs
{}
```

:::{div}
:class: afondo
This is an “In depth” section. If you choose the core route, it disappears from the page.
:::

## The viewers

Below the key programs there is a viewer. This is how you use it:

- **Step ▶** runs the next line; **◀** goes back; **Play** moves on by itself.
- The line marked with **▶** is the one that has just run.
- In **Memory**, each variable appears with the tag of its **type**: `Int64`, `Float64`, `String`… A single number is one box; a vector is a row of boxes numbered **from 1**. Whatever has just changed is highlighted in burgundy.
- The **local** variables of a loop or a function have a dashed border: they exist while the loop or the call lasts, and then they disappear.
- When the program evaluates a condition, you see it in three stages: the expression, the expression with the values it has at that moment, and the result (`true` or `false`).
- The **trace table** fills in by itself, one row per pass of the loop (or one row per line, if there is no loop).

The programs run as they do in the Julia REPL, the window where you type line by line. The viewer's console shows the value of every line that isn't an assignment.

## The same idea in three languages

Every chapter from here on has a box with the same problem solved in Julia, in Python and in R. It lets you see what is particular to Julia and what all languages share.
