# last verified: v0.8.2 | 2026.12.29 | CURRENT 0.8.2 CONTRACT REVIEW

## Reference: RBL 0.8.2 syntax

This page describes the syntax implemented by the RBL 0.8.2 frontend. Bounded f-string format specifications are part of the language contract. Proposals for future versions are not part of this specification.

## Programs and functions

A program contains function and `struct` declarations. The executable entry point is a zero-argument `main` function.

```rbl
func add(a int, b int) int (
    return a + b
)

func main() (
    set answer = add(20, 22)
    print(answer)
)
```

A function declaration has the form `func name(parameters) ReturnType (` followed by its body and a closing `)`. The return-type annotation is optional; without one, a function that returns no value produces `Unit`. Parameter types follow parameter names. Parameter values are checked against the declared types when the function is called.

Recursive calls are supported. Functions are not overloaded by signature; when a function name is declared more than once, the last definition is used (covered by `duplicate_functions.rbl`). Return-type annotations are parsed but are not enforced by the runtime in 0.8.2; do not treat them as a statically verified return contract.

## Declaring and updating variables

```rbl
set count = 10
let count = 11
let count += 4
let count *= 2
let count++
let ++count
```

- `set name = expression` declares a new variable. A duplicate declaration is an error.
- `let name = expression` updates an existing variable. An unknown name is an error.
- Ordinary assignment requires the new runtime value to have the same type as the existing value.
- Compound assignment uses `let` with `+=`, `-=`, `*=`, `/=` or `%=`.
- Increment/decrement statements use `let name++`, `let name--`, `let ++name` or `let --name`; they are statements, not expressions.

Blocks do not introduce nested lexical scopes: blocks inside a function share that function's variable environment. `set` checks whether a name already exists before evaluating the right-hand side; `let` evaluates the RHS before checking that the name exists and that its runtime type is compatible. This difference is observable when the RHS has side effects or fails.

## Types and values

RBL stores dynamically typed runtime values, while also supporting checks for declared function parameter types. Struct instances are represented as dictionaries at runtime, not as distinct objects with a full class/type system.

| Type/value | Description |
|---|---|
| `int` | Signed 64-bit integer. Checked integer operations report a runtime error on overflow. |
| `float` | IEEE-754 binary64 floating-point value. |
| `string` | UTF-8 string represented internally as a NUL-terminated string. Embedded NUL escapes are rejected. |
| `bool` | `true` or `false`. |
| `Unit` | Absence of a useful result; a function that returns no value produces `Unit`. |
| `null` | A distinct value, not equal to `Unit`. |
| list | Mutable, indexed sequence of values. |
| dictionary | Mutable mapping from keys to values. |
| tuple | Ordered, immutable sequence of values. |
| struct instance | Record represented at runtime as a dictionary of fields; there is no separate struct runtime type. |

Local variables are declared without annotations: `set x = 1`. The `x: int` syntax for ordinary variables is not implemented.

## Literals

```rbl
set decimal = 17
set separated = 1_000_000
set hex = 0xFF
set binary = 0b1010
set octal = 0o755
set float_a = 1.5
set float_b = 1.5e-3
set legacy_float = 10f
set yes = true
set empty = null
set text = "RBL"
```

A leading zero does not imply octal: `017` is decimal seventeen. Octal requires the `0o` prefix. Numeric literals support underscore separators. The `f` suffix is also accepted for float literals.

## Comments and strings

Both comment forms are single-line comments:

```rbl
// C-style line comment
# hash-style line comment
```

Strings support `\\n`, `\\t`, `\\r`, `\\\\`, `\\"`, `\\xNN`, `\\uXXXX` and `\\UXXXXXXXX` escape sequences. Triple-quoted strings can span multiple lines.

F-strings support expression interpolation, escaped braces and a deliberately small format specification:

```rbl
set name = "RBL"
set value = 42
print(f"{name}: {value}")
print(f"braces: {{ and }}")
print(f"hex={255:x}, pi={3.14159:.2f}")
print(f"name={name:*>8}")
```

The format grammar is `[[fill]align][width][.precision][type]`:

- `align` is `<` (left), `>` (right) or `^` (center). An optional `fill` is exactly one UTF-8 code point immediately before the alignment character; `{` and `}` are reserved and cannot be used as fill. A fill-plus-alignment pair takes precedence even when the fill itself is `<`, `>` or `^` (for example, `<<6` or `^^7`). The default fill is a space. Without an explicit alignment, numeric conversions are right-aligned and string/default conversions are left-aligned. For centered output, an odd extra padding code point is placed on the right.
- `width` is a decimal minimum width from 0 through 1,000,000. Width counts Unicode code points, not UTF-8 bytes or terminal display cells.
- `.precision` is an integer from 0 through 17. It is supported for floats; integer precision and precision combined with `s` are runtime format errors. With no explicit float type, a precision selects `g` formatting. For `f`/`F` and `e`/`E`, precision counts digits after the decimal point; for `g`/`G`, it counts significant digits.
- Integer types are `d` (decimal), `b` (binary), `o` (octal), `x` (lowercase hexadecimal) and `X` (uppercase hexadecimal). Base conversions do not add `0b`, `0o` or `0x` prefixes.
- Float types are `f`, `F`, `e`, `E`, `g` and `G`, following the corresponding C floating-point conversion styles.
- `s` converts any supported RBL value using `str()`.

Without a type, values use the same conversion as ordinary interpolation through `str()`. An omitted specification and an empty specification (`{value:}`) therefore behave identically. Width and alignment are applied after conversion. A type that does not match the runtime value, integer precision, or another runtime-incompatible combination raises a clear runtime error. Malformed syntax, unsupported type letters, missing precision digits and values beyond the width/precision limits are compile-time parser errors.

The format is parsed as RBL syntax. A leading `0` is a width digit, not a zero-padding flag; use an explicit fill/alignment pair such as `0>8` for zero fill. When a nonzero width is requested, string output must be valid UTF-8 so its code-point width can be measured; without width, string bytes are preserved. Dynamic/nested specifications, sign flags, grouping, locale controls and arbitrary printf strings are not supported. The Linux and Windows backends implement the same conversion and code-point width rules. The `\\0` escape is rejected because runtime strings are NUL-terminated.

## Operators

### Arithmetic

| Operator | Meaning |
|---|---|
| `+` | Addition; also string concatenation. |
| `-` | Subtraction. |
| `*` | Multiplication. |
| `/` | Division. |
| `%` | Integer remainder; operands must be `int`. |

Integer division truncates toward zero. The remainder has the sign of the dividend: `-10 % 3 == -1`. For float remainder, use the global function `fmod(a, b)`. Division or remainder by zero raises a runtime error.

### Comparisons and logic

Comparison operators: `==`, `!=`, `<`, `>`, `<=`, `>=`.

Logical operators: `and`, `or`, `not`; `!` is an alternative spelling of `not`.

`and` and `or` are **not short-circuiting**: both operands are evaluated. The right-hand expression can therefore fail or produce side effects even when the left-hand value already determines the Boolean result.

`is` checks value/object identity, while `==` checks equality. Lists, tuples and dictionaries compare their contents recursively; dictionary key order does not affect equality. Two distinct containers with equal contents can compare equal with `==` but not be identical under `is`.

### Conditional expression

```rbl
set message = "ok" if (valid) else "invalid"
```

Only the selected branch is evaluated. Keep `if` on the same source line as the expression it qualifies.

## Conditions and loops

```rbl
if (score >= 90) (
    print("high")
) elif (score >= 60) (
    print("medium")
) else (
    print("low")
)
```

Range loops:

```rbl
for (i in 0..5) (
    print(i)
)

for (i in 0..=5) (
    print(i)
)
```

`..` excludes the upper bound; `..=` includes it. Iteration over a list and condition loops are also supported:

```rbl
for (item in items) (
    print(item)
)

for (running) (
    if (done) ( break )
)
```

`break` exits the innermost loop; `continue` advances to its next iteration. Both are compile-time errors outside a loop. `for (condition)` repeats its body while the condition is true.

Nested loops are supported. `for (x in ...)` accepts a range, list or tuple. A range/list/tuple loop variable remains bound after a loop if at least one iteration ran; no binding is introduced when the loop executes zero times. List/tuple length is checked on each iteration, so mutations in the body can affect loop termination. General dictionary iteration and tuple destructuring in loop headers are not implemented.

## `switch`

```rbl
switch (code) (
    case 1 ( print("one") )
    case 2, 3 ( print("two or three") )
    case 4..=9 ( print("range") )
    default ( print("other") )
)
```

`case` supports comma-separated values and ranges. `default` provides the fallback branch. The subject must be a variable or a literal; arbitrary expressions with side effects are rejected because the subject is checked during case matching.

## Lists

```rbl
set values = [10, 20, 30]
print(values[0])
let values[1] = 25
print(len(values))
print(20 in values)
```

Indexing is zero-based. An index must be an integer within the list bounds. Lists are mutable, can be nested and can contain mixed value types. The `in` operator checks immediate scalar elements in lists and tuples; nested lists, dictionaries and tuples are skipped, so membership is not recursive. For dictionaries, `key in dictionary` checks whether a key exists. When the right-hand operand is a string, `in` checks for a substring; `rbl.string.contains(text, part)` is also available.

Negative indexing, slicing and list concatenation with `+` are not implemented.

## Dictionaries

```rbl
set config = {"mode": "safe", "retries": 3}
print(config["mode"])
let config["retries"] = 4
print("mode" in config)
print(len(config))
```

Dictionary keys are scalar values; lists, dictionaries and tuples are rejected as keys. Tested key types include `int`, `float` and `string`. Equal floating-point zero values (`0.0` and `-0.0`) address the same key. A NaN key is matched by its exact IEEE-754 payload so that a stored NaN key remains findable and updateable, even though ordinary `NaN == NaN` is false. A missing key returns `Unit` (`()`), not `null`; use `in` to test whether the key exists. Dictionary equality is deep and independent of key order. Printed key order follows the hash-table layout and is not a stable ordering contract. Recursive list/dictionary/tuple values are supported; their string representation marks a repeated reference as `<cycle>` rather than recursing indefinitely.

## Tuples

```rbl
set pair = (10, 20)
print(pair[0])
print(len(pair))
```

`(value)` groups an expression, `()` creates an empty tuple, and `(a, b)` creates a tuple. Tuples support indexing, length, printing and deep equality. Tuple elements cannot be reassigned. An empty tuple is not the same as `Unit`, which is returned by a function with no value.

## Structs and receiver methods

```rbl
struct Point (
    x int
    y int
)

func (p Point) move(dx int, dy int) (
    let p.x = p.x + dx
    let p.y = p.y + dy
)

set p = Point(3, 4)
p.move(1, 2)
print(p.x)
```

A struct must be declared before use. Its constructor takes one positional argument per field, in declaration order. An instance is a dictionary keyed by field names and prints like a dictionary. A receiver method call is lowered to an ordinary function call with the receiver as the first argument. The receiver type does not provide a distinct runtime class and is not enforced as object identity.

## I/O and the standard library

Global built-ins and namespace functions are available without `import`. See the [standard-library reference](standard-library.md) for signatures and platform details. Source imports and user-defined modules are not available in this version.

## Common errors and semantic boundaries

- Duplicate `set` declarations and `let` assignments to unknown names are errors.
- Passing a value that does not match a declared parameter type is an error.
- `%` with a float is invalid; use the global `fmod` function.
- Non-integer or out-of-range list indices are errors.
- `break`/`continue` outside loops and ranges outside `for` headers are errors.
- `and`/`or` evaluate both operands.
- `null` and `Unit` are distinct values.
- A missing dictionary key evaluates to `Unit`, not `null`.
- Function arity is checked before argument expressions are evaluated; parameter types are checked after argument evaluation.

## Not implemented

See the [complete limitations list](limitations.md): imports, multi-file compilation, user-declared global variables/constants, exceptions, `defer`, lambdas/closures, named/default/variadic arguments, overloads, async/await, destructuring, slices and negative indexing. The predefined `rbl.math.pi` and `rbl.math.e` values are built-in namespace constants, not user-declared globals.
