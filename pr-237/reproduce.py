"""Run three versions of one file on the same input and compare the results.

before     reader.py before PR #237 of Claude-Code-Usage-Monitor (c59a83b)
after      reader.py after the PR (d86350c)
bot's fix  the PR plus the change the review bot proposed

Usage, with the dependencies of Claude-Code-Usage-Monitor installed:

    git clone https://github.com/Maciek-roboblog/Claude-Code-Usage-Monitor.git
    python reproduce.py Claude-Code-Usage-Monitor
"""
import io
import json
import pathlib
import subprocess
import sys
import tarfile
import tempfile

READER = "src/claude_monitor/data/reader.py"
VERSIONS = [("before", "c59a83b", False), ("after", "d86350c", False), ("bot's fix", "d86350c", True)]
TIME = "2026-07-31T10:00:00Z"

# The four edits in the bot's proposed diff, and nothing else.
BOT_FIX = [
    ("    deduped: Dict[str, UsageEntry] = {}\n",
     "    deduped: Dict[str, UsageEntry] = {}\n    seen_hashes: Set[str] = set()\n"),
    ("            deduped,\n            include_raw",
     "            deduped,\n            seen_hashes,\n            include_raw"),
    ("    deduped: Dict[str, UsageEntry],\n    include_raw",
     "    deduped: Dict[str, UsageEntry],\n    seen_hashes: Set[str],\n    include_raw"),
    ("first_sighting = unique_hash is None or unique_hash not in deduped\n",
     "first_sighting = unique_hash is None or unique_hash not in seen_hashes\n"
     "                    if unique_hash is not None:\n"
     "                        seen_hashes.add(unique_hash)\n"),
]

RUN = """
import json, logging, sys
sys.path.insert(0, sys.argv[1])
logging.disable(logging.CRITICAL)
from claude_monitor.data.reader import load_usage_entries
entries, raw = load_usage_entries(data_path=sys.argv[2], include_raw=True)
print(json.dumps([sorted(e.output_tokens for e in entries), len(raw or [])]))
"""


def line(key, tokens, readable=True):
    """One log line. Without a timestamp the program cannot parse it."""
    data = {
        "type": "assistant",
        "message": {
            "id": "m" + key,
            "model": "claude-3-5-sonnet-20241022",
            "usage": {"input_tokens": 10, "output_tokens": tokens},
        },
        "requestId": "r" + key,
    }
    if readable:
        data["timestamp"] = TIME
    return json.dumps(data)


BROKEN, VALID = line("1", 5, readable=False), line("1", 50)
CASES = [
    ("same unreadable line, three times", [BROKEN] * 3),
    ("same message, partial then complete", [line("1", 5), VALID]),
    ("unreadable, then valid, then another message", [BROKEN, VALID, line("2", 7)]),
    ("a message, unreadable, valid, another message", [line("3", 9), BROKEN, VALID, line("2", 7)]),
]


def extract(repo, commit, target, with_fix):
    archive = subprocess.run(
        ["git", "-C", str(repo), "archive", commit, "src"], check=True, capture_output=True
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(target, filter="data")
    if with_fix:
        path = target / READER
        text = path.read_text(encoding="utf-8")
        for old, new in BOT_FIX:
            assert text.count(old) == 1, old
            text = text.replace(old, new)
        path.write_text(text, encoding="utf-8")


def main():
    repo = pathlib.Path(sys.argv[1])
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        for number, (_, commit, with_fix) in enumerate(VERSIONS):
            extract(repo, commit, tmp / str(number), with_fix)
        for number, (title, lines) in enumerate(CASES):
            print(title)
            data = tmp / ("case%d" % number)
            data.mkdir()
            (data / "log.jsonl").write_text("\n".join(lines), encoding="utf-8")
            for index, (name, _, _) in enumerate(VERSIONS):
                out = subprocess.run(
                    [sys.executable, "-c", RUN, str(tmp / str(index) / "src"), str(data)],
                    check=True, capture_output=True, text=True,
                ).stdout
                tokens, raw = json.loads(out.splitlines()[-1])
                print("  %-10s messages counted: %d %-10s raw lines: %d" % (name, len(tokens), tokens, raw))


if __name__ == "__main__":
    main()
