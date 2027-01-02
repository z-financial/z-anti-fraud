"""Track handoffs in this checkout. Letters stay in their original conversations."""

import argparse
from contextlib import contextmanager
from dataclasses import astuple, dataclass
from datetime import datetime, timezone
import os
from pathlib import Path
import sys
import tempfile
import time


LOCAL = Path(__file__).resolve().parent / ".local"
INDEX = LOCAL / "INDEX.md"
HEADER = """# Local mailbox

Times are UTC. Use [mailbox.py](../mailbox.py) to update this private register.

| ID | Posted | From | To | Request | Location | Reply to | Status | Updated | Result or missing material |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
"""
STATUS = {"ack": "Acknowledged", "missing": "Missing", "done": "Completed"}


@dataclass
class Letter:
    key: str
    posted: str
    sender: str
    recipient: str
    request: str
    location: str
    reply: str
    status: str
    updated: str
    note: str

    def route(self):
        return self.sender.casefold(), self.recipient.casefold()

    def line(self):
        return "| " + " | ".join(astuple(self)) + " |"


def field(value):
    value = value.strip()
    if not value or len(value) > 160 or not value.isprintable() or "|" in value:
        raise ValueError("Use 1 to 160 printable characters on one line without a pipe.")
    return value


def check_reply(original, sender, recipient):
    if original.route() != (recipient.casefold(), sender.casefold()):
        raise ValueError(f"A reply must go from {original.recipient} to {original.sender}.")


def read():
    data = INDEX.read_text(encoding="utf-8-sig")
    if not data.startswith(HEADER):
        raise ValueError("Unexpected mailbox header. Check the original register.")
    letters = {}
    for line in data[len(HEADER):].splitlines():
        cells = line.split("|")
        key = f"MB-{len(letters) + 1:04d}"
        if len(cells) != 12 or cells[0] or cells[-1]:
            raise ValueError(f"Malformed mailbox row at {key}.")
        letter = Letter(*(field(cell) for cell in cells[1:-1]))
        if letter.key != key or letter.status not in {"Pending", *STATUS.values()}:
            raise ValueError(f"Unexpected ID or status at {key}.")
        if letter.reply != "-":
            if letter.reply not in letters:
                raise ValueError(f"Unknown parent at {key}.")
            check_reply(letters[letter.reply], letter.sender, letter.recipient)
        letters[key] = letter
    return letters


@contextmanager
def locked():
    # Lock a separate file because each update replaces the index. Closing releases it.
    LOCAL.mkdir(exist_ok=True)
    # Keep private files ignored even on branches predating the mailbox.
    try:
        with (LOCAL / ".gitignore").open("x", encoding="utf-8") as ignore:
            ignore.write("*\n")
    except FileExistsError:
        pass
    with (LOCAL / "index.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def save(letters):
    data = HEADER + "".join(letter.line() + "\n" for letter in letters.values())
    temp = tempfile.NamedTemporaryFile(dir=LOCAL, delete=False, suffix=".tmp")
    path = Path(temp.name)
    try:
        with temp:
            temp.write(data.encode("utf-8"))
            temp.flush()
            os.fsync(temp.fileno())
        # Windows previews can briefly prevent replacement.
        for attempt in range(6):
            try:
                path.replace(INDEX)
                return
            except PermissionError:
                if os.name != "nt" or attempt == 5:
                    raise
                time.sleep(0.1)
    finally:
        path.unlink(missing_ok=True)


def post(letters, args, now):
    parent = "-"
    if args.reply:
        parent = args.reply.upper()
        if parent not in letters:
            raise ValueError(f"Unknown letter {parent}.")
        check_reply(letters[parent], args.sender, args.recipient)
    key = f"MB-{len(letters) + 1:04d}"
    new = Letter(key, now, args.sender, args.recipient, args.request, args.location,
                 parent, "Pending", now, "-")
    for old in letters.values():
        if (old.status != "Completed" and old.route() == new.route()
                and old.request == new.request and old.location == new.location
                and old.reply == new.reply):
            return old
    letters[key] = new
    save(letters)
    return new


def update(letters, args, now):
    key = args.key.upper()
    if key not in letters:
        raise ValueError(f"Unknown letter {key}.")
    letter = letters[key]
    if letter.recipient.casefold() != args.recipient.casefold():
        raise ValueError(f"Only the recipient can update {key}.")
    if letter.status == "Completed":
        raise ValueError(f"{key} is already completed. Post a follow-up.")
    if args.cmd == "done" and letter.status != "Acknowledged":
        raise ValueError("Verify the letter and acknowledge it before completion.")
    letter.status = STATUS[args.cmd]
    letter.updated = now
    letter.note = getattr(args, "note", "-")
    save(letters)
    return letter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init", help="create the register once, preserving existing entries")
    view = sub.add_parser("list", help="show open letters, optionally by recipient")
    view.add_argument("recipient", nargs="?", type=field)
    view.add_argument("--all", action="store_true", help="include completed letters")
    send = sub.add_parser("post", help="register a request and its conversation location")
    for name in ("sender", "recipient", "request", "location"):
        send.add_argument(name, type=field)
    send.add_argument("--reply", metavar="MB-ID", type=field)
    for command, help_text in (("ack", "confirm receipt after reading"),
                               ("missing", "record what is missing"),
                               ("done", "close with a result")):
        action = sub.add_parser(command, help=help_text)
        action.add_argument("recipient", type=field)
        action.add_argument("key", type=field)
        if command != "ack":
            action.add_argument("note", type=field)
    args = parser.parse_args()
    if args.cmd == "list":
        matches = [item.line() for item in read().values()
                   if (not args.recipient or args.recipient.casefold() == item.recipient.casefold())
                   and (args.all or item.status != "Completed")]
        print("\n".join(matches) or "No matching letters.")
        return
    with locked():
        if args.cmd == "init":
            if INDEX.exists():
                read()
            else:
                save({})
            print(INDEX)
            return
        letters = read()
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
        operation = post if args.cmd == "post" else update
        print(operation(letters, args, now).line())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except FileNotFoundError as exc:
        if exc.filename == str(INDEX):
            raise SystemExit("Mailbox missing. Check the checkout and backups. Use init only for first setup.")
        raise SystemExit(str(exc))
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))
