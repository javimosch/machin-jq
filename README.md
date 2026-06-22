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
