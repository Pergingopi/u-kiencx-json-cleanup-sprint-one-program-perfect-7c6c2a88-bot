"""Deliver the judged text: a Node.js JSON-cleanup program.

One file, standard library only. Running it writes the program
below to ``entry.txt`` in the output folder (``/output`` in the
grader), clearing that folder's contents first and staging the
write inside it so the rename never crosses filesystems. The
program itself is 936 characters, inside the 1,000 gate.
"""

import os

ENTRY_TEXT = """\
// JSON cleanup: first record per id wins, then sort by numeric id.
// Node.js 22, standard library only.
const chunks = [];
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => chunks.push(chunk));
process.stdin.on("end", () => {
  const text = chunks.join("").trim();
  const records = text ? JSON.parse(text) : [];

  // One pass: the Map keeps the first record for each id, so
  // later duplicates are dropped whatever data they carry.
  const firstById = new Map();
  for (const record of records) {
    if (!firstById.has(record.id)) firstById.set(record.id, record);
  }

  // Three-way numeric comparison: negatives first, large safe
  // integers in true order, no string order or subtraction.
  const cleaned = [...firstById.values()].sort((a, b) =>
    a.id < b.id ? -1 : a.id > b.id ? 1 : 0
  );

  // Records go back untouched, every field preserved.
  process.stdout.write(JSON.stringify(cleaned));
});
"""


def resolve_output():
    """OUTPUT_DIR if set, else /output, else ./output for hand runs."""
    override = os.environ.get("OUTPUT_DIR")
    if override:
        return override
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output"
    return os.path.join(os.getcwd(), "output")


def empty_folder(folder):
    """Remove everything inside ``folder``; never the folder itself,
    which may be a mount point in the grader."""
    for name in os.listdir(folder):
        path = os.path.join(folder, name)
        if os.path.isdir(path) and not os.path.islink(path):
            empty_folder(path)
            os.rmdir(path)
        else:
            os.unlink(path)


def publish(folder, text):
    os.makedirs(folder, exist_ok=True)
    empty_folder(folder)
    staged = os.path.join(folder, ".entry-staging.tmp")
    with open(staged, "w", encoding="utf-8", newline="\n") as sink:
        sink.write(text)
    os.chmod(staged, 0o644)
    os.replace(staged, os.path.join(folder, "entry.txt"))


def main():
    publish(resolve_output(), ENTRY_TEXT)


if __name__ == "__main__":
    main()
