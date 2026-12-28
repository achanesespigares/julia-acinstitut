---
title: Lab
subtitle: Your own Julia, step by step, in the browser (under construction)
---

In the Python and R books, the lab runs your code in the browser itself and draws it step by step, like the viewers in the chapters. For Julia, nothing like that was ready-made: there is still no complete Julia for the browser. So we are building it ourselves. This lab has **as much as you can have today**, and it will grow with the book.

:::{important} What there is today
| | What it is | Status |
|---|---|---|
| **Julia in the browser** | Your program, run and drawn right here, as in the chapters | Works with the part of Julia used in the published chapters; it grows with the book |
| **Julia in the cloud** | Real, complete Julia on a remote computer, with nothing to install | Works |
| **Julia on your computer** | Julia installed on your machine: the way people really work | Works |
:::

## 1 · Julia in the browser

Write your program, or choose an example, and press **Run and watch, step by step**. If you want to follow some variables in the trace table, write their names separated by commas.

```{anywidget} ../widgets/traza-jl.mjs
{"config":{"tipo":"laboratorio"}}
```

:::{note} How it works internally
Julia can't run in a browser yet: before running each function, it compiles it with LLVM, a huge compiler that doesn't fit here. This lab is an **interpreter of our own**: it reads your program with the Julia grammar from [tree-sitter](https://tree-sitter.github.io/) and runs it following Julia's rules. Integers have 64 bits and wrap around as they do in Julia, decimals use the same standard, positions in a string are counted in UTF-8 bytes and errors come with the same text.

To make sure it doesn't stray from Julia by even a millimeter, each program in the chapters and a whole set of tests run with the interpreter and with real Julia, and the two traces are compared step by step: variables, types, console and errors. When there is something it can't do, **it says so** and sends you to the cloud, instead of making up a result. The part it understands grows with each new chapter.
:::

## 2 · Julia in the cloud

For what the browser lab can't do yet, this button opens a Jupyter notebook with the complete **Julia 1.13** on a computer from [mybinder.org](https://mybinder.org), a free service that doesn't ask you to sign up. (The notebook's welcome text is in Spanish.) Type in a cell and press **Shift + Enter**. You can copy and paste the programs in the book just as they are.

{button}`Open Julia in the cloud <https://2i2c.mybinder.org/v2/gh/achanesespigares/julia-acinstitut/laboratorio?urlpath=lab/tree/laboratorio/laboratorio.ipynb>`

If it doesn't start, try [Binder's general address](https://mybinder.org/v2/gh/achanesespigares/julia-acinstitut/laboratorio?urlpath=lab/tree/laboratorio/laboratorio.ipynb), which chooses one of its servers.

Keep three things in mind:

- **It takes a while to start.** Binder prepares a computer for you: in our tests, that took about four minutes. If the service is very busy, it may take longer or not start at all; try again a while later.
- **It is temporary.** If you leave the session unused for a while, it closes and whatever you wrote is lost. To keep it, download the notebook (*File → Download*).
- **We didn't make it.** mybinder.org is a public service of the Jupyter community, funded by donations. Treat it kindly.

## 3 · Julia on your computer

This is the way people really work, and the one the Julia project itself recommends. The official installer gives you the latest stable version and a tool, `juliaup`, for changing versions whenever you like.

- **Windows**: the official installer is at [install.julialang.org/Julia.appinstaller](https://install.julialang.org/Julia.appinstaller). If you have access to the Microsoft Store, you can also type this in the console:

  ```text
  winget install --name Julia --id 9NJNWW8PVKMN -e -s msstore
  ```

- **macOS and Linux**: type this in the terminal:

  ```text
  curl -fsSL https://install.julialang.org | sh
  ```

Then type `julia` to open the REPL, the window where you talk to Julia line by line. The programs in the book give the same results there as in the viewers. The full instructions are on the [official downloads page](https://julialang.org/downloads/).
