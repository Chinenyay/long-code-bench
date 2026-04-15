# count-tokens

Count the number of tokens in a text file with `tiktoken`.

```bash
uv run python count_tokens.py path/to/file.txt
```

Use a model-specific encoding when needed:

```bash
uv run python count_tokens.py path/to/file.txt --model gpt-4o-mini
```

Files that contain strings like `<|endoftext|>` no longer fail by default. Those are
counted as ordinary text tokens unless you opt into special-token handling:

```bash
uv run python count_tokens.py path/to/file.txt --special-tokens allow
```
