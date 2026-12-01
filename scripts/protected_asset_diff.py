"""Guard protected Asset history against in-place edits and deletion."""
import argparse
import re
import subprocess

PROTECTED = ("Master/", "Archive/", "Unused/")
ARCHIVE_DATE = re.compile(r" \d{4}-\d{2}-\d{2}(?: \(\d+\))?")


def tree(repo, ref):
    data = subprocess.check_output(["git", "-C", str(repo), "ls-tree", "-rz", ref])
    entries = {}
    for entry in data.decode().split("\0"):
        if entry:
            meta, path = entry.split("\t", 1)
            mode, kind, blob = meta.split()
            entries[path] = (mode, blob)
    return entries


def archive_preserves(path, entry, after):
    if not path.startswith("Master/"):
        return False
    relative = path.removeprefix("Master/")
    parent, _, name = relative.rpartition("/")
    stem, dot, extension = name.rpartition(".")
    if not dot:
        stem, extension = name, ""
    else:
        extension = dot + extension
    prefix = "Archive/" + (parent + "/" if parent else "") + stem
    return any(candidate.startswith(prefix) and
               ARCHIVE_DATE.fullmatch(candidate.removeprefix(prefix)[:-len(extension)]
                                       if extension else candidate.removeprefix(prefix)) and
               value == entry
               for candidate, value in after.items())


def validate(before, after):
    errors = []
    for path, entry in before.items():
        if not path.startswith(PROTECTED):
            continue
        current = after.get(path)
        if current == entry:
            continue
        if path.startswith("Master/") and archive_preserves(path, entry, after):
            continue
        errors.append(path)
    if errors:
        raise ValueError("Protected Asset files were modified or deleted without a Master-to-Archive move: "
                         + ", ".join(sorted(errors)))
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("--repo", default=".")
    args = parser.parse_args()
    validate(tree(args.repo, args.base), tree(args.repo, args.head))
    print("Protected Asset diff is valid")


if __name__ == "__main__":
    main()
