# machin-jq

A tiny **`jq`-style JSON path query CLI** written in **[machin](https://github.com/javimosch/machin)** (MFL). Reads JSON (stdin or a file) and prints the value at a path — `.key`, `.a.b`, `.items[0]`, `.items[2].name`, or `.` for the whole document. Single native binary, links only libc.

Part of [**awesome-machin**](https://github.com/javimosch/awesome-machin) — the machin ecosystem.

## Why it exists (dogfooding)

Every earlier machin tool parsed JSON by fragile string-search (`index(body, "\"key\":")`). Building this tool drove a real **JSON path engine into machin**: the `json_get(json, path)` builtin, which walks the document respecting nesting and string escapes and returns `(value, err)` — so a missing path is distinguishable from a present-but-empty value (extending machin's `value, err :=` convention to JSON).

## Build

Needs the [machin](https://github.com/javimosch/machin) compiler with `json_get` (v0.12.0+) on `PATH` and a C compiler. No OpenSSL needed — it's pure libc.

```bash
./build.sh                          # → ./machin-jq
MACHIN=~/ai/machin/machin ./build.sh
```

## Use

```bash
echo '{"name":"machin","tags":["lang","native"]}' | ./machin-jq .name
#   "machin"
echo '{"tags":["lang","native"]}' | ./machin-jq '.tags[1]'
#   "native"
./machin-jq -r .name data.json      # -r unquotes string scalars
#   machin
```

It pairs with [machin-fetch](https://github.com/javimosch/machin-fetch) for a fully-native HTTPS-to-query pipeline:

```bash
machin-fetch https://api.github.com/repos/javimosch/machin | machin-jq -r .full_name
#   javimosch/machin
```

Paths: `.key` object member · `[n]` array index · chain them (`.a.b[0].c`) · `.` is the whole document · a bare `foo` is treated as `.foo`. A scalar prints as its JSON text (`"hi"`, `42`, `true`, `null`); `-r` unquotes and unescapes string scalars. Exit status is non-zero if the path is missing or the input is empty.

## How it works

The whole CLI is [`jq.src`](jq.src). The query is one builtin call:

```machin
value, err := json_get(json, path)
if len(err) > 0 { println("machin-jq: " + err + ": " + path) exit(1) }
```

`json_get` is a non-allocating scanner: it follows the path, skipping values not on it (respecting nested objects/arrays and escaped strings), and returns the located value's raw JSON text — no tree is built.

## Layout

```
machin-jq/
├── jq.src        # the whole query CLI (MFL)
├── build.sh      # encode → compile to native
└── README.md
```

## Filter mode — benchmark vs Blood's 15× claim

`machin-jq` also implements the filter query shape `.[] | select(.key OP value)` (`OP` ∈ `>= <= != == > <`) over a top-level JSON array, streamed directly over mmap bytes. [Blood](https://blood-lang.org/) claims **15× faster than jq** at filtering a 15 MB JSON file.

Corpus: `bench/users15mb.json` — 15 MB, 152,514 flat user records (`python3 bench/gen-corpus.py` regenerates). Query: `.[] | select(.age > 30)` → 119,899 matching records. pve2 CT 203 (i5-13400T, 8 cores, quiet), jq 1.7, warm cache.

| program | `real` | vs jq |
|---|---|---|
| `jq -c '.[] \| select(.age > 30)'` | 492ms | 1.0× |
| `machin-jq '.[] \| select(.age > 30)'` | **48ms** | **~10.25× faster** |

**~10.25× faster than jq — short of Blood's claimed 15×, which stands.** The scan is single-threaded: one pass over mmap bytes extracting the key inline (no DOM, no regex, no per-element copies); matches print as their raw input bytes. Peak RSS 57 MB (input + output buffer).

Honest caveats:

- **Float formatting differs**: input `9520.0` is echoed raw, jq normalizes to `9520`. Filtering and record selection are exact — every output line differs from jq's only in trailing-`.0` floats (1,218 of 119,899 lines in this corpus).
- Key matching is byte-exact at object depth 1 (no escaped keys); nested objects/arrays inside records are scanned correctly but only depth-1 keys are compared.
- This is a compiled-to-purpose scanner, the same trick Blood plays — it is not a general jq replacement. Path queries (`.a.b[0]`) use the original `json_get` engine.

Reproduce:

```bash
./build.sh
python3 bench/gen-corpus.py
time ./machin-jq '.[] | select(.age > 30)' bench/users15mb.json | wc -l
time jq -c '.[] | select(.age > 30)' bench/users15mb.json | wc -l
```
