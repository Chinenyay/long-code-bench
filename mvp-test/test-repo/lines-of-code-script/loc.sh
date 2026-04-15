#!/usr/bin/env bash
set -eo pipefail

usage() {
    echo "Usage: $(basename "$0") <repo-path>"
    echo "Count lines of code in a repository, grouped by language."
    exit 1
}

[ $# -lt 1 ] && usage

repo="$1"

if [ ! -d "$repo" ]; then
    echo "Error: '$repo' is not a directory" >&2
    exit 1
fi

repo="$(cd "$repo" && pwd)"

# Map an extension (or special filename) to a language name
ext_to_lang() {
    case "$1" in
        sh|bash|zsh)                lang="Shell" ;;
        py|pyw|pyi)                 lang="Python" ;;
        js|mjs|cjs)                 lang="JavaScript" ;;
        ts|mts|tsx)                 lang="TypeScript" ;;
        jsx)                        lang="JSX" ;;
        rb|rake)                    lang="Ruby" ;;
        java)                       lang="Java" ;;
        kt|kts)                     lang="Kotlin" ;;
        scala)                      lang="Scala" ;;
        go)                         lang="Go" ;;
        rs)                         lang="Rust" ;;
        c|h)                        lang="C" ;;
        cpp|cxx|cc|hpp|hxx)         lang="C++" ;;
        cs)                         lang="C#" ;;
        swift)                      lang="Swift" ;;
        m|mm)                       lang="Objective-C" ;;
        php)                        lang="PHP" ;;
        pl|pm)                      lang="Perl" ;;
        r|R)                        lang="R" ;;
        lua)                        lang="Lua" ;;
        hs)                         lang="Haskell" ;;
        ex|exs)                     lang="Elixir" ;;
        erl|hrl)                    lang="Erlang" ;;
        clj|cljs|cljc)              lang="Clojure" ;;
        dart)                       lang="Dart" ;;
        zig)                        lang="Zig" ;;
        nim)                        lang="Nim" ;;
        sql)                        lang="SQL" ;;
        html|htm)                   lang="HTML" ;;
        css)                        lang="CSS" ;;
        scss)                       lang="SCSS" ;;
        sass)                       lang="Sass" ;;
        less)                       lang="Less" ;;
        xml|xsl|xslt)              lang="XML" ;;
        json)                       lang="JSON" ;;
        yaml|yml)                   lang="YAML" ;;
        toml)                       lang="TOML" ;;
        ini|cfg)                    lang="INI" ;;
        md|mdx)                     lang="Markdown" ;;
        dockerfile)                 lang="Dockerfile" ;;
        makefile|mk)                lang="Makefile" ;;
        cmake)                      lang="CMake" ;;
        tf|tfvars)                  lang="Terraform" ;;
        proto)                      lang="Protobuf" ;;
        graphql|gql)                lang="GraphQL" ;;
        vue)                        lang="Vue" ;;
        svelte)                     lang="Svelte" ;;
        *)                          lang="" ;;
    esac
    echo "$lang"
}

# Directories to skip
skip_re='/(\.git|node_modules|vendor|\.venv|venv|__pycache__|\.mypy_cache|\.tox|dist|build|target|\.next|\.nuxt|\.output|coverage|\.cache)/'

tmpfile="$(mktemp)"
trap 'rm -f "$tmpfile"' EXIT

find "$repo" -type f -print0 | grep -zZv -E "$skip_re" | while IFS= read -r -d '' file; do
    basename="${file##*/}"
    ext="${basename##*.}"

    # Handle extensionless files by name
    lower_basename="$(echo "$basename" | tr '[:upper:]' '[:lower:]')"
    if [ "$ext" = "$basename" ]; then
        case "$lower_basename" in
            dockerfile) ext="dockerfile" ;;
            makefile)   ext="makefile" ;;
            *)          continue ;;
        esac
    fi

    lang="$(ext_to_lang "$ext")"
    [ -z "$lang" ] && continue

    lines="$(wc -l < "$file" 2>/dev/null)" || continue
    # trim whitespace (macOS wc pads output)
    lines="$(echo "$lines" | tr -d ' ')"

    echo "$lang $lines"
done > "$tmpfile"

total_lines=0
total_files=0

# Aggregate by language
results="$(awk '
{
    lang = $1
    lines = $2
    sum[lang] += lines
    count[lang]++
    total_lines += lines
    total_files++
}
END {
    for (lang in sum)
        printf "%s %d %d\n", lang, sum[lang], count[lang]
}
' "$tmpfile" | sort -t' ' -k2 -rn)"

total_lines="$(awk '{ s += $2 } END { print s+0 }' "$tmpfile")"
total_files="$(awk 'END { print NR+0 }' "$tmpfile")"

if [ "$total_files" -eq 0 ]; then
    echo "No recognized source files found in '$repo'."
    exit 0
fi

printf "\n%-20s %10s %8s\n" "Language" "Lines" "Files"
printf "%-20s %10s %8s\n" "--------------------" "----------" "--------"

echo "$results" | while read -r lang lines files; do
    printf "%-20s %10d %8d\n" "$lang" "$lines" "$files"
done

printf "%-20s %10s %8s\n" "--------------------" "----------" "--------"
printf "%-20s %10d %8d\n" "Total" "$total_lines" "$total_files"
echo
