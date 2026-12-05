#!/usr/bin/env python3
#
# Copyright (C) 2005 - present  Alexander Czutro <github@czutro.ch>
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# For more details, see the provided licence file or
# <http://www.gnu.org/licenses>.
#
################################################################### aczutro ###

"""
Golden-response test runner for the czutils command-line applications.

Each target is a subdirectory of tests/ that contains:

  fixture.sh  builds the fixture; run in a fresh, empty directory before each
              exercise.
  exercises/  one file per exercise, named NNN.txt (001.txt, 002.txt, ...).
              Its first line "$ COMMAND" is the stimulus; the rest is the
              expected response: the exit code, stdout, stderr and the
              resulting tree of the fixture directory, with file contents.

The applications are always run from the working copy (bin/ and src/), never
from an installed version.  See tests/README.md for details.

Usage: tests/run.py [TARGET [NUMBER ...]] [--coverage] [--accept]
"""

import argparse
import difflib
import os
import shlex
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


_TESTS = Path(__file__).resolve().parent
_REPO = _TESTS.parent
_BIN = _REPO / "bin"
_SRC = _REPO / "src"


@dataclass(frozen=True)
class Options:
    """
    The command line of the runner.
    """
    oTarget: str | None
    numbers: list[int]
    bCoverage: bool
    bAccept: bool
#Options


def _parseCommandLine() -> Options:
    """
    :return: the runner's command line bundled in an Options object.
    """
    P = argparse.ArgumentParser(description="Runs the golden-response tests.")
    P.add_argument("target", nargs='?', default=None,
                   help="Run only this target, e.g. 'hide'.")
    P.add_argument("numbers", metavar="NUMBER", type=int, nargs='*',
                   help="Run only these exercises of TARGET.")
    P.add_argument("--coverage", dest="bCoverage", action="store_true",
                   help="Measure branch coverage and print the report.")
    P.add_argument("--accept", dest="bAccept", action="store_true",
                   help="Overwrite the exercise files of failed exercises with "
                        "the actual responses.")
    args = P.parse_args()
    return Options(oTarget=args.target,
                   numbers=args.numbers,
                   bCoverage=args.bCoverage,
                   bAccept=args.bAccept,
                   )
#_parseCommandLine


def _section(title: str, text: str) -> list[str]:
    """
    :return: a response section: a title line, then the text's lines.  A
             missing newline at the end is marked like diff does.
    """
    lines = [f"--- {title}"] + text.splitlines()
    if text and not text.endswith("\n"):
        lines.append("\\ no newline at end")
    #if
    return lines
#_section


def _escape(content: bytes) -> str:
    """
    :return: content on one line, with newlines etc. as escape sequences.
    """
    text = content.decode("utf-8", errors="backslashreplace")
    return text.encode("unicode_escape").decode("ascii")
#_escape


def _tree(root: Path) -> list[str]:
    """
    :return: one line per entry under root, sorted by path:
             "d PATH" for directories, "l PATH -> TARGET" for symlinks,
             "f PATH: CONTENT" for files.
    """
    entries = []
    for dirPath, dirNames, fileNames in os.walk(root):
        for name in dirNames + fileNames:
            path = Path(dirPath) / name
            rel = path.relative_to(root)
            if path.is_symlink():
                entries.append((str(rel), f"l {rel} -> {os.readlink(path)}"))
            elif path.is_dir():
                entries.append((str(rel), f"d {rel}"))
            elif path.is_file():
                entries.append((str(rel),
                                f"f {rel}: {_escape(path.read_bytes())}"))
            else:
                entries.append((str(rel), f"? {rel}"))
            #else
        #for
    #for
    return [line for _, line in sorted(entries)]
#_tree


def _makeWritable(root: Path) -> None:
    """
    Gives the owner full access to every directory under root (not following
    symlinks), so that a fixture with read-only directories can be deleted.
    """
    for dirPath, dirNames, _ in os.walk(root):
        for name in dirNames:
            path = Path(dirPath) / name
            if not path.is_symlink():
                path.chmod(0o700)
            #if
        #for
    #for
#_makeWritable


def _command(exercise: Path) -> str | None:
    """
    :return: the command line on the exercise file's first line "$ COMMAND",
             or None if the first line has no such form.
    """
    firstLine = exercise.read_text().partition("\n")[0]
    if firstLine.startswith("$ "):
        return firstLine[2:]
    #if
    return None
#_command


def _runExercise(targetDir: Path, command: str, env: dict[str, str]) -> str:
    """
    Builds the fixture in a fresh directory, runs command in it and records
    the response.

    :return: the stimulus and the response in the exercise-file format.
    """
    with tempfile.TemporaryDirectory(prefix="czutils-test-") as tmp:
        root = Path(tmp)
        subprocess.run(["bash", str(targetDir / "fixture.sh")],
                       cwd=root, check=True, stdin=subprocess.DEVNULL)
        P = subprocess.run(shlex.split(command),
                           cwd=root, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, check=False,
                           timeout=60,
                           )
        lines = [f"$ {command}",
                 "--- exit",
                 str(P.returncode),
                 ] \
                + _section("stdout", P.stdout) \
                + _section("stderr", P.stderr) \
                + ["--- tree"] \
                + _tree(root)
        _makeWritable(root)
    #with
    return "\n".join(lines) + "\n"
#_runExercise


def _runTarget(targetDir: Path,
               numbers: list[int],
               env: dict[str, str],
               bAccept: bool,
               ) -> int:
    """
    Runs the exercises of one target and compares the actual responses with
    the expected ones.

    :param numbers: Exercise numbers to run; all if empty.
    :param bAccept: If true, writes the actual response to the exercise file
                    of each failed exercise.

    :return: the number of failed exercises.
    """
    failed = 0
    for exercise in sorted((targetDir / "exercises").glob("[0-9][0-9][0-9].txt")):
        if numbers and int(exercise.stem) not in numbers:
            continue
        #if
        name = f"{targetDir.name} {exercise.stem}"
        oCommand = _command(exercise)
        if oCommand is None:
            failed += 1
            print(f"FAIL  {name}  first line is not '$ COMMAND'")
            continue
        #if
        command = oCommand
        expected = exercise.read_text()
        actual = _runExercise(targetDir, command, env)
        if actual == expected:
            print(f"ok    {name}  {command}")
            continue
        #if
        failed += 1
        print(f"FAIL  {name}  {command}")
        sys.stdout.writelines(
            difflib.unified_diff(expected.splitlines(keepends=True),
                                 actual.splitlines(keepends=True),
                                 fromfile=f"expected {exercise.name}",
                                 tofile="actual",
                                 ))
        if bAccept:
            exercise.write_text(actual)
            print(f"      accepted: {exercise.relative_to(_REPO)}")
        #if
    #for
    return failed
#_runTarget


def _coverageWrappers(wrapperDir: Path, dataFile: Path) -> None:
    """
    Writes one wrapper per app in bin/ that runs the app under coverage.py.
    The app is started as bin/APP, so its program name stays APP.
    """
    for app in sorted(_BIN.iterdir()):
        if not app.is_file():
            continue
        #if
        wrapper = wrapperDir / app.name
        wrapper.write_text(
            "#!/bin/sh\n"
            f"exec {shlex.quote(sys.executable)} -m coverage run"
            " --branch --parallel-mode"
            f" --data-file={shlex.quote(str(dataFile))}"
            f" --source={shlex.quote(str(_SRC / 'czutils'))}"
            f" {shlex.quote(str(app))} \"$@\"\n")
        wrapper.chmod(0o755)
    #for
#_coverageWrappers


def _coverageReport(dataFile: Path) -> None:
    """
    Combines the coverage data of all app runs and prints the report.
    """
    coverage = [sys.executable, "-m", "coverage"]
    subprocess.run(coverage + ["combine", "--quiet",
                               f"--data-file={dataFile}"],
                   check=True)
    print()
    subprocess.run(coverage + ["report", "--show-missing",
                               f"--data-file={dataFile}"],
                   cwd=_REPO, check=False)
#_coverageReport


def main() -> None:
    """
    Main routine of the test runner.
    """
    options = _parseCommandLine()

    targets = sorted(d for d in _TESTS.iterdir()
                     if (d / "exercises").is_dir())
    if options.oTarget is not None:
        targets = [d for d in targets if d.name == options.oTarget]
        if not targets:
            print(f"run.py: unknown target '{options.oTarget}'",
                  file=sys.stderr)
            sys.exit(2)
        #if
    elif options.numbers:
        print("run.py: exercise numbers need a target", file=sys.stderr)
        sys.exit(2)
    #elif

    if options.bCoverage \
            and subprocess.run([sys.executable, "-m", "coverage", "--version"],
                               capture_output=True, check=False
                               ).returncode != 0:
        print("run.py: --coverage needs coverage.py", file=sys.stderr)
        sys.exit(2)
    #if

    with tempfile.TemporaryDirectory(prefix="czutils-cov-") as tmp:
        env = dict(os.environ)
        env["PYTHONPATH"] = str(_SRC)
        env["COLUMNS"] = "80"  # argparse's help layout
        binDir = _BIN
        dataFile = Path(tmp) / "coverage"
        if options.bCoverage:
            binDir = Path(tmp) / "bin"
            binDir.mkdir()
            _coverageWrappers(binDir, dataFile)
        #if
        env["PATH"] = f"{binDir}{os.pathsep}{env.get('PATH', '')}"

        failed = 0
        for targetDir in targets:
            failed += _runTarget(targetDir, options.numbers, env,
                                 options.bAccept)
        #for

        if options.bCoverage:
            _coverageReport(dataFile)
        #if
    #with

    print()
    if failed:
        print(f"{failed} exercise(s) FAILED"
              f"{' (accepted)' if options.bAccept else ''}")
        sys.exit(1)
    #if
    print("all exercises ok")
    sys.exit(0)
#main


if __name__ == '__main__':
    main()
#if


### aczutro ###################################################################
