---
title: Strings and characters
subtitle: What is inside a string, letter by letter and byte by byte
kernelspec:
  name: julia
  display_name: Julia
---

```{anywidget} ../widgets/rutas.mjs
{}
```

## Starting point

You have been using strings since the first chapter: `println("The average is ", average)`, `"pass"`, `"Ana"`. But so far a string was a solid block: you stored it, printed it and not much else. With a student file, on the other hand, you need to get the initial of each name, put the last names in uppercase, count letters or split a line such as `Ana,9.0` into its two pieces of data.

## The question

What is a string on the inside? How do you get one letter, go through a string letter by letter, change it or split it into pieces?

## The idea

A piece of text, a **`String`**, is a row of **characters**. Each character is a value of type **`Char`** and is written in single quotes: `'a'`, `'é'`, `'7'`. A string goes in double quotes: `"café"`.

Internally, Julia stores the string as **bytes**, with the **UTF-8** encoding: the letters of the English alphabet take up 1 byte; `é`, `ñ` or `ü`, 2; most emojis, 4. And the indices of a string **count bytes, not letters**. In `"hello"` it makes no difference, because each letter is one byte. In `"fiancée"` it does: the `é` takes up bytes 6 and 7, so `s[6]` is `'é'`, `s[7]` is not a valid position and `s[8]` is the last `e`.

:::{important} Go through the string, don't count positions by hand
`length(s)` counts letters and `ncodeunits(s)` counts bytes. With accents, the two don't match. To go letter by letter, use `for c in s` or `collect(s)`; if you need the positions, `eachindex(s)` gives the valid ones. Don't use `1:length(s)`. And remember that a string **can't be changed**: `s[1] = 'X'` gives an error. To change it, you build a new string.
:::

## Building it

### 1 · A string is a row of characters

:::{tip} Predict
`s[1]` is the first letter of `"hello"`. What type is it: `String` or `Char`? And what will `initial + 1` be?
:::

```{code-cell} julia
s = "hello"
initial = s[1]
final = s[end]
n = length(s)
code = Int(initial)
following = initial + 1
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/06-strings-1.json","config":{"etiqueta":"String · Char","idea":"A string is a row of characters, each with its index. s[1] is not a one-letter string: it is a Char, a single character, which internally is a number.","letras":true,"titulo":"Letters with a number"}}
```

The viewer draws `s` as a row of boxes, just like a vector, with the index below each letter. `s[1]` is `'h'`, in single quotes: it is not the string `"h"` but a **character**, a value of type `Char`. `s[end]` is the last letter, and `length(s)` is how many there are.

Internally, each character is a number: its code in the **Unicode** table. `Int('h')` gives 104. That is why `'h' + 1` makes sense: it is the next character in the table, `'i'`. And `'d' - 'a'` gives 3, the distance between the two letters. The viewer writes the code next to each `Char`.

### 2 · Accented letters take up more space

:::{tip} Predict
`"fiancée"` has 7 letters. What will `s[7]` give?
:::

```{code-cell} julia
s = "fiancée"
n = length(s)
b = ncodeunits(s)
e = s[6]
i = nextind(s, 6)
s[7]
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/06-strings-2.json","config":{"etiqueta":"UTF-8 · indices","idea":"The indices of a string count bytes. The é starts at byte 6 and takes up byte 7 too, so 7 is not a valid index: after the é comes the last e, at 8.","letras":true,"titulo":"The é takes up two bytes"}}
```

`length(s)` gives 7 letters, but `ncodeunits(s)` gives 8 bytes: the `é` takes up two. In the viewer, its box is wider, it is marked “2 bytes” and it has two numbers below it: the 6, which is its index, and a 7 crossed out.

`s[6]` is `'é'`. To find out where the next letter starts, `nextind(s, 6)` gives 8. And `s[7]` stops with an error that explains everything: ``StringIndexError: invalid index [7], valid nearby indices [6]=>'é', [8]=>'e'``. The 7 falls in the middle of the `é`, and Julia tells you which valid positions are nearby.

Why doesn't Julia count in letters, as R and Python do? Because with bytes, going to position `i` is immediate: Julia jumps straight to that byte. If it counted letters, it would have to go through the string from the beginning, because it doesn't know how many letters of several bytes come before. You will see this in the “In depth” section.

### 3 · Going through a string

:::{tip} Predict
How many vowels does `"El Niño"` have? Does the capital `E` count?
:::

```{code-cell} julia
phrase = "El Niño"
vowels = 0
for c in lowercase(phrase)
    if c in "aeiou"
        vowels += 1
    end
end
vowels
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/06-strings-3.json","config":{"columnas":["c","vowels"],"etiqueta":"for c in s","fila_en":"fin_iteracion","idea":"for c in s makes one pass for each letter, whether it has one byte or two. c in \"aeiou\" asks whether the letter is in that string.","letras":true,"titulo":"Letter by letter"}}
```

`for c in text` makes one pass **for each letter**, not for each byte: the `ñ` is a single pass, even though it takes up two bytes. That way you don't have to think about indices. Before that, `lowercase(phrase)` puts the string in lowercase, so that the `E` counts as an `e`.

`c in "aeiou"` asks whether the character `c` is among the letters of that string. The table shows each letter and the count: 3 vowels, the `e`, the `i` and the `o`.

If you also need the position, `eachindex(phrase)` gives the valid indices, skipping the bytes in the middle of a letter: for `"El Niño"`, 1, 2, 3, 4, 5, 6 and 8.

### 4 · Building new strings

:::{tip} Predict
The variables `name` and `surname` are in lowercase. What will `full` look like? And what will happen on the last line?
:::

```{code-cell} julia
name = "ana"
surname = "pérez"
full = titlecase(name * " " * surname)
greeting = "Hello, $full. Your name has $(length(name)) letters."
shout = uppercase(greeting)
no_accent = replace(full, "é" => "e")
full[1] = 'X'
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/06-strings-4.json","config":{"etiqueta":"* · $ · replace","idea":"Each function returns a new string and leaves the original as it was. And a string can't be modified box by box: s[1] = 'X' gives an error.","letras":true,"titulo":"New strings from others"}}
```

In Julia you **join strings with `*`**, not with `+`: `name * " " * surname` gives `"ana pérez"`. It may look strange, but in mathematics `*` is the operation that doesn't have to be commutative, and neither is joining strings: `"ab"` is not `"ba"`. For the same reason, `"ha"^3` is `"hahaha"`. `titlecase` puts the first letter of each word in uppercase.

Inside a string, `$full` inserts the value of the variable, and `$(…)` inserts the value of any expression, such as `$(length(name))`. This is called **interpolation**, and it is the most convenient way to write a string with data in it.

`uppercase` puts everything in uppercase, the `é` included. `replace(full, "é" => "e")` changes each `"é"` into an `"e"`. The arrow `=>` makes a **pair**, “this becomes this”. You can give several: `replace(s, "á" => "a", "é" => "e")`.

None of these functions changes the original string: they all return a new one. The fact is that a `String` **can't be modified**. The last line tries, and Julia answers that there is no `setindex!` for a `String`: there is no way to change box 1 of a string.

### 5 · Splitting and joining

:::{tip} Predict
`split` cuts a string into pieces. What type will the pieces be?
:::

```{code-cell} julia
line = "Ana,9.0,Biel,4.0"
parts = split(line, ",")
students = parts[1:2:end]
grades = parse.(Float64, parts[2:2:end])
joined = join(students, " and ")
pos = findfirst(',', line)
```

```{anywidget} ../widgets/traza-jl.mjs
{"archivo":"datos/trazas/06-strings-5.json","config":{"etiqueta":"split · join · parse","idea":"split cuts the string at each comma and gives a vector of pieces. parse converts a piece of text into a number. join does the opposite of split: it glues the pieces together with whatever you tell it in between.","letras":true,"titulo":"From a line to data"}}
```

`split(line, ",")` cuts at each comma and gives a vector with the four pieces. Its type is not `Vector{String}` but `Vector{SubString{String}}`. A **`SubString`** is a piece that doesn't copy the letters: it remembers which string it comes from and which bytes it lies between. You use it like any other string.

The odd-numbered pieces are names and the even-numbered ones are grades. The grades are still text: `"9.0"` is not the number 9.0. `parse(Float64, "9.0")` converts it, and with the dot, `parse.(Float64, …)`, they are all converted at once. The `Float64` at the beginning takes no dot: it is the same for all of them.

`join(students, " and ")` does the opposite of `split`: it glues the pieces together with `" and "` in between. And `findfirst(',', line)` says at which index the first comma is: 4. If it doesn't find one, it returns `nothing`.

::::{div}
:class: afondo
### 6 · UTF-8, byte by byte

`codeunits(s)` shows the actual bytes. For the `ñ`, `codeunits("ñ")` gives `UInt8[0xc3, 0xb1]`: two bytes. In binary:

```text
0xc3 = 110 00011       the 110 says: “this letter takes up 2 bytes”
0xb1 = 10 110001       the 10 says: “I am the continuation of a letter”
```

If you remove the markers, you are left with `00011 110001`, which is 241: `Int('ñ')`. That is how UTF-8 works. A one-byte letter starts with 0, just as in the old ASCII, so any ASCII text is also valid UTF-8. Letters of 2, 3 and 4 bytes start with `110`, `1110` or `11110`, and their continuation bytes start with `10`.

That is why Julia can recognize an index that falls in the middle of a letter: byte 7 of `"fiancée"` starts with `10`. And that is why its indices are in bytes: going to byte `i` is immediate, while finding letter number `i` means going through the string from the beginning. If you want letter number `k`, you can write `collect(s)[k]`, or ask Julia for the index with `nextind(s, 0, k)`.

### SubString: pieces without a copy

`split`, `strip` and `chop` return `SubString` values. A `SubString` stores only three things: the original string, where it starts and how many bytes it takes up. For `w = split("hello world")[1]`, `parent(w)` is the whole string, with no copy. Splitting a string of a million words doesn't copy a single letter.

### What a person sees as one letter

`length` counts Unicode characters, but they don't always match what we see. `"👍🏽"` (the thumbs-up with a skin tone) gives a `length` of 2 and takes up 8 bytes: it is two characters, the thumb and the tone, which are drawn together. To count what a person sees as one letter, you have to use `graphemes`, from the `Unicode` module: `length(graphemes("👍🏽"))` gives 1.
::::

:::{admonition} The same idea in three languages
:class: seealso
| | Julia | Python | R |
|---|---|---|---|
| First letter | `s[1]` | `s[0]` | `substr(s, 1, 1)` |
| A type of its own for a character? | yes, `Char` (`'a'`) | no: a one-letter string | no: a one-letter string |
| Indices count | bytes | letters | letters |
| `"fiancée"`, position 6 | `s[6]` gives `'é'` | `s[5]` gives `'é'` | `substr(s, 6, 6)` gives `"é"` |
| Number of letters | `length(s)` | `len(s)` | `nchar(s)` |
| Join | `a * b` | `a + b` | `paste0(a, b)` |
| With data inside | `"You have $n"` | `f"You have {n}"` | `paste0("You have ", n)` |
| Split | `split(s, ",")` | `s.split(",")` | `strsplit(s, ",")[[1]]` |

All three store immutable strings. Python and R hide the bytes: they always count in letters. Python pays for it in memory (a single emoji makes every letter of the string take up 4 bytes), and R in time (with accents, to reach letter `i` it goes through the string from the beginning).
:::

## Connections

- You go through a string as you go through a vector, with `for` and comprehensions, and many vector functions also work with strings: `length`, `collect`, `reverse`, `filter`, `count`, `findfirst`.
- The pair `"é" => "e"` is a `Pair`, the building block of the **dictionaries** in the next chapter: `Dict("Ana" => 9.0, "Biel" => 4.0)`.
- Splitting lines of text into data is just what a CSV file reader does. You will see it in *Data tables*.

## What is still missing

With `split` you have turned `"Ana,9.0,Biel,4.0"` into names and grades. But they have ended up in two separate vectors, and to find Biel's grade you have to look up the position of his name and then look at that position in the other vector. Couldn't we ask directly for the grade of `"Biel"`? For that you need a structure that stores name-grade **pairs**: the dictionary, in [Tuples and dictionaries](07-tuples-and-dictionaries.md).

## Exercises

1. **Initials.** With `name = "Ana Pérez"`, get the string `"AP"`. Hint: `split` and `first`.

2. **Counting letters.** How many letters are there in `"Hello, moon!"`, without counting the punctuation or the space? Use `count` with `isletter`.

3. **Palindromes.** Write a function `is_palindrome(s)` that says whether a string reads the same backward, ignoring spaces, punctuation and capitals. Try it with `"A man, a plan, a canal: Panama"`. Hint: `filter(isletter, s)`, `lowercase` and `reverse`.

4. **Predict.** With `s = "piñata"`, what do `length(s)`, `ncodeunits(s)`, `s[3]` and `s[4]` give?

5. **The Caesar cipher.** Julius Caesar encrypted his messages by changing each letter into the one three places further along. Encrypt `"hello"` with `join([c + 3 for c in "hello"])`. What do you get? How would you decrypt it?

6. **Counting words.** How many words are there in `"  The cat   eats  fish "`? What happens if you use `split(s, " ")` instead of `split(s)`?

::::{div}
:class: afondo
7. **The bits of the ñ.** Check that `codeunits("ñ")` gives `0xc3` and `0xb1`. Write the two bytes in binary with `bitstring`, remove the UTF-8 markers and check that what is left is `Int('ñ')`.

8. **Letters that aren't one.** What do `length`, `ncodeunits` and `length(graphemes(…))` give for `"👍🏽"`? (`graphemes` needs `using Unicode`.) Why don't the three match?
::::

## Answers

1. `join(first.(split(name)))` gives `"AP"`. `split(name)` gives `["Ana", "Pérez"]`, `first.(…)` gets the first letter of each piece, `['A', 'P']`, and `join` puts them together.
2. `count(isletter, "Hello, moon!")` gives `9`.
3. One solution:

   ```julia
   function is_palindrome(s)
       t = lowercase(filter(isletter, s))
       return t == reverse(t)
   end
   ```

   `is_palindrome("A man, a plan, a canal: Panama")` gives `true`. Be careful with accents: in `"Noël sees Leon"`, the `ë` is not the same as the `e`, and the function gives `false`. You can fix it by removing the accents first with `replace`.
4. `length(s)` gives 6 and `ncodeunits(s)` gives 7: the `ñ` takes up 2 bytes. `s[3]` is `'ñ'`, and `s[4]` gives a `StringIndexError`: byte 4 is the second half of the `ñ`.
5. You get `"khoor"`. To decrypt it, you subtract: `join([c - 3 for c in "khoor"])` gives `"hello"`.
6. `length(split(s))` gives 4: without a separator, `split` cuts at the spaces and discards the empty pieces. With `split(s, " ")` you get empty pieces `""` between consecutive spaces.

::::{div}
:class: afondo
7. `bitstring(0xc3)` is `"11000011"` and `bitstring(0xb1)` is `"10110001"`. Without the markers `110` and `10` you are left with `00011` and `110001`; together, `00011110001`, which is 241, the same as `Int('ñ')`.
8. `length("👍🏽")` gives 2, `ncodeunits` gives 8 and `length(graphemes("👍🏽"))` gives 1. It is two Unicode characters of 4 bytes each (the thumb and the tone modifier) that are drawn as a single one.
::::
