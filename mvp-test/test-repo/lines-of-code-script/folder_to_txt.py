import os

def write_files_to_single_txt(input_dir, output_file):
    """
    Recursively reads all files in the directory and writes their contents 
    into a single text file with directory structure and filenames indicated.

    Args:
        input_dir (str): Path to the input directory.
        output_file (str): Path to the output .txt file.
    """
    try:
        with open(output_file, 'w', encoding='utf-8') as output:
            for root, dirs, files in os.walk(input_dir):
                # Skip certain directories (e.g., .env, __pycache__, node_modules, etc.)
                skip_dirs = {'.git', 'vendor', '.env', '__pycache__', 'venv', '.venv', 'node_modules', '.git', 'mypy_cache', '.tox', 'dist', 'build', 'target', '.next', '.nuxt', '.output', '.coverage', '.cache'}
                dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith('.')]

                relative_root = os.path.relpath(root, input_dir)
                output.write(f"\nDIRECTORY: {relative_root}\n")
                output.write("=" * 50 + "\n")

                for file in files:
                    # Skip .log files and any that start with '.'
                    if file.endswith('.log') or file.startswith('.'):
                        continue

                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, input_dir)
                    output.write(f"\nFILE: {relative_path}\n")
                    output.write("-" * 50 + "\n")

                    try:
                        with open(file_path, 'r', encoding='utf-8') as file_content:
                            output.write(file_content.read())
                    except Exception as e:
                        output.write(f"[Error reading file: {e}]\n")

                    output.write("\n" + "-" * 50 + "\n")
    
        print(f"All files in '{input_dir}' have been written to '{output_file}'")
    except Exception as e:
        print(f"Error during processing: {e}")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Merge all files in a directory into a single text file.")
    parser.add_argument("input_dir", type=str, help="The directory to process.")
    parser.add_argument("output_file", type=str, help="The output text file.")

    args = parser.parse_args()

    write_files_to_single_txt(args.input_dir, args.output_file)
