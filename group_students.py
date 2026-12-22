import argparse

from group_splitter import split_into_groups


def read_names() -> list[str]:
    names: list[str] = []
    while True:
        line = input("Enter a student name (empty line to finish): ")
        name = line.strip()
        if not name:
            break
        names.append(name)
    return names


def read_group_count() -> int:
    while True:
        raw = input("How many groups? ").strip()
        try:
            count = int(raw)
        except ValueError:
            print("Error: please enter a whole number.")
            continue
        if count < 1:
            print("Error: the number of groups must be at least 1.")
            continue
        return count


def print_groups(groups: list[list[str]]) -> None:
    for index, group in enumerate(groups, start=1):
        print(f"Group {index}:")
        for name in group:
            print(f"  {name}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Randomly split student names into evenly sized groups."
    )
    parser.parse_args()
    try:
        names = read_names()
        group_count = read_group_count()
    except EOFError:
        return
    groups = split_into_groups(names, group_count)
    print_groups(groups)


if __name__ == "__main__":
    main()
