"""Starts a program the way a person does and looks at what it shows. Delivered next to the approved tests that use it.

A test gives the arguments, what is typed, and files that are already in the folder; it states what must be shown
(normal output and error text together), the exit code and what the program leaves in files. Every call of one test uses
the same folder, which starts empty: a second start sees what the first one saved.
"""
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone

TIMEOUT_SEC = 5
MAX_SHOWN = 20000
# What an interpreter shows when the program stopped by an error nobody handled (Python; Node ends with its version).
_CRASHED = re.compile(r'^(Traceback \(most recent call last\)| +File "[^"\n]+", line \d+|Node\.js v\d)', re.M)


def start(base, folder, file, args=(), stdin="", files=None):
    """Start `file` (in `base`) once, inside `folder`. What a person could see: exit code, shown text, files left."""
    for name, text in (files or {}).items():
        path = os.path.join(folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
    environment = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
    try:
        done = subprocess.run([sys.executable, os.path.join(base, file), *args], input=stdin.encode("utf-8"), cwd=folder,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT_SEC, env=environment)
        code, out = done.returncode, done.stdout
    except subprocess.TimeoutExpired as exc:
        code, out = None, exc.output or b""
    left = {}
    for where, _, names in os.walk(folder):
        for name in names:
            path = os.path.join(where, name)
            if len(left) < 20 and os.path.isfile(path) and not os.path.islink(path):
                with open(path, "rb") as handle:
                    left[os.path.relpath(path, folder).replace(os.sep, "/")] = handle.read(MAX_SHOWN).decode("utf-8", "replace")
    return {"exit_code": code, "shown": out.decode("utf-8", "replace").replace("\r\n", "\n")[:MAX_SHOWN], "files": left}


def _there(text, shown):
    """Whether `text` is in what was shown; {today} in it stands for the date of the run, as YYYY-MM-DD."""
    if "{today}" not in text:
        return text in shown
    # the start ended a moment ago, perhaps before midnight, and its clock may be on UTC or on local time
    ends = [clock - timedelta(minutes=back) for clock in (datetime.now(), datetime.now(timezone.utc)) for back in (0, 2)]
    return any(text.replace("{today}", day) in shown for day in {end.strftime("%Y-%m-%d") for end in ends})


def _ended_well(code, exit_code, shows, shown=""):
    """An exit code the test states is required; a crash also ends with 1 and is not that. One it leaves out must not decide in silence: a normal end (0), or the
    program's own refusal (2) when the test states the text it shows. A crash is never right."""
    if exit_code and _CRASHED.search(shown):
        return False
    return code == exit_code if exit_code is not None else code == 0 or (code == 2 and bool(shows))


def differences(seen, exit_code=None, shows=(), hides=(), creates=None):
    """[(what is wrong, the expected text it is about)] between what was seen and what a test states."""
    found = []
    if seen["exit_code"] is None:
        return [(f"it did not end within {TIMEOUT_SEC} s (does it wait for more input?)", "")]
    if not _ended_well(seen["exit_code"], exit_code, shows, seen["shown"]):
        crashed = seen["exit_code"] == exit_code
        found.append((f"exit code {seen['exit_code']}, " + ("but from an error the program did not handle" if crashed
                                                            else f"expected {exit_code or 0}"), ""))
    found += [("a required text is not shown", text) for text in shows if not _there(text, seen["shown"])]
    found += [("a text that must not be shown is shown", text) for text in hides if _there(text, seen["shown"])]
    for name, texts in (creates or {}).items():
        if name not in seen["files"]:
            found.append((f"the file {name} is not there", ""))
        else:
            found += [(f"a required text is not in the file {name}", text) for text in texts if not _there(text, seen["files"][name])]
    return found


def run_program(test, file, args=(), stdin="", files=None, exit_code=None, shows=(), hides=(), creates=None):
    """For a unittest test method: start the program and fail the test when something differs."""
    if not hasattr(test, "_program_folder"):
        folder = tempfile.TemporaryDirectory()
        test.addCleanup(folder.cleanup)
        test._program_folder = folder.name
    seen = start(os.path.dirname(os.path.abspath(__file__)), test._program_folder, file, args, stdin, files)
    found = differences(seen, exit_code, shows, hides, creates)
    if found:
        test.fail("; ".join(f"{what}: {text!r}" if text else what for what, text in found) + f"\nshown:\n{seen['shown']}")
