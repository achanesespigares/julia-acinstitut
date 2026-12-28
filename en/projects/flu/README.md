# The boarding school flu

Project 1 in the book *Mirar y ver · Julia · how your code thinks* (AC Institut).

An SIR model of the flu outbreak at an English boarding school in 1978, fitted to the 14 days of data.

- `julia --project=. analysis.jl`: fits the model, saves the plot in `flu.svg` and runs the tests.
- `julia --project=. test/runtests.jl`: only the tests.
- `notebook.jl`: open it in Pluto (`using Pluto; Pluto.run()`) to move β and γ with sliders.

On another computer, install the packages first: `julia --project=. -e 'using Pkg; Pkg.instantiate()'`.

## The data

`data/boarding_school.csv`: boys in bed and convalescent boys, from January 22 to February 4, 1978.

- Original source: Anonymous (1978). Influenza in a boarding school. *British Medical Journal*, March 4, 1978, p. 587.
- Transcription: R package outbreaks (`influenza_england_1978_school`), which takes it from De Vries and others (2006), *A Course in Mathematical Biology*, chapter 9.
