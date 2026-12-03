import subprocess


def main() -> None:
    result = subprocess.run(
        ["git", "diff", "--name-only", "HEAD~1", "HEAD"],
        capture_output=True,
        text=True,
    )
    for name in result.stdout.splitlines():
        try:
            with open(name, encoding="utf-8") as f:
                contents = f.read()
        except FileNotFoundError:
            continue
        print(name)
        print(contents, end="")


if __name__ == "__main__":
    main()
