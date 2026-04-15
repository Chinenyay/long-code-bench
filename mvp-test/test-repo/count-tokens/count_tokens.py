from __future__ import annotations

import argparse
from pathlib import Path

import tiktoken


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Count the number of tokens in a text file with tiktoken."
    )
    parser.add_argument("file", type=Path, help="Path to the .txt file to count.")
    parser.add_argument(
        "--encoding",
        default="cl100k_base",
        help="tiktoken encoding name to use. Ignored when --model is set.",
    )
    parser.add_argument(
        "--model",
        help="Model name to infer the encoding from, for example gpt-4o-mini.",
    )
    parser.add_argument(
        "--input-encoding",
        default="utf-8",
        help="Text encoding used to read the file.",
    )
    parser.add_argument(
        "--special-tokens",
        choices=("text", "allow", "error"),
        default="text",
        help=(
            "How to handle special-token strings such as <|endoftext|>. "
            "'text' counts them as ordinary text, 'allow' encodes registered "
            "special tokens as special tokens, and 'error' keeps tiktoken's "
            "strict default behavior."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    text = args.file.read_text(encoding=args.input_encoding)
    encoder = (
        tiktoken.encoding_for_model(args.model)
        if args.model
        else tiktoken.get_encoding(args.encoding)
    )
    if args.special_tokens == "text":
        tokens = encoder.encode_ordinary(text)
    elif args.special_tokens == "allow":
        tokens = encoder.encode(text, allowed_special="all")
    else:
        tokens = encoder.encode(text)

    token_count = len(tokens)
    print(token_count)


if __name__ == "__main__":
    main()
