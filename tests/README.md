# czutils tests

The tests of czutils are **golden-response tests**: every exercise applies a fixed
stimulus to an application and compares the complete response with an expected
response that has been reviewed by a human.  The reviewed expectation is the
oracle; the code is never checked against itself.

The applications are always run from the working copy (`bin/` and `src/`), never
from an installed version.


## Running the tests

```
tests/run.py                      # all targets
tests/run.py hide                 # one target
tests/run.py hide 17 23           # some exercises of one target
tests/run.py --coverage           # additionally print the branch-coverage report
tests/run.py --accept             # overwrite the exercise files of failed exercises
```

The runner prints one line per exercise, `ok` or `FAIL`, followed by a unified
diff (expected vs actual) for each failure.  Its exit code is 0 if all exercises
passed, 1 if at least one failed, and 2 on a usage error.

`--coverage` needs coverage.py, a development dependency (see `pyproject.toml`).


## Layout

Each target is a subdirectory of `tests/` that contains:

| File               | Content                                                       |
|--------------------|---------------------------------------------------------------|
| `fixture.sh`       | Builds the fixture.  Run in a fresh, empty directory before each exercise. |
| `exercises/NNN.txt`| One exercise: the stimulus and the expected response.        |

Exercises are numbered by their file names: `001.txt`, `002.txt`, etc.  Other files
in `exercises/` are ignored.  New exercises get the next free number; existing
ones are never renumbered, so that the history of each file stays meaningful.

Every piece of information is stored in exactly one place: the command line exists
only in its exercise file.  To list all commands of a target, run
`head -qn1 tests/hide/exercises/*.txt`.


## Format of the exercise files

An exercise file holds the stimulus followed by four sections of expected
response:

```
$ hide k
--- exit
1
--- stdout
--- stderr
hide: warning: destination '.k' already exists -- skipping 'k'
--- tree
f ..d: d\n
f .c: c\n
l .d -> a
...
```

| Section      | Content                                                          |
|--------------|------------------------------------------------------------------|
| `$ COMMAND`  | The stimulus: the command line, run in the fixture directory.    |
| `--- exit`   | The exit code.                                                   |
| `--- stdout` | Standard output, line by line.                                   |
| `--- stderr` | Standard error, line by line.                                    |
| `--- tree`   | Every entry of the fixture directory after the command.          |

The command line is split like a shell would split it (quotes are respected),
but it is not run by a shell: no pipes, redirections or variables.

A section title directly followed by the next title means the section is empty.
If an output doesn't end with a newline, its last line is followed by the line
`\ no newline at end`, as in `diff`.

The tree is sorted by path.  Paths are relative to the fixture directory and
include subdirectories (`e/ef`).  The first letter of each line gives the type of
the entry, as in `find -printf %y`:

| Line             | Meaning                                                        |
|------------------|----------------------------------------------------------------|
| `f a: a\n`       | Regular file `a`, followed by its content.                     |
| `d e`            | Directory `e`.                                                 |
| `l f -> a`       | Symlink `f` and its target as stored in the link (whether or not the target exists). |
| `? x`            | Anything else (fifo, device, …).                               |

File content is written on one line, with escape sequences for special characters
(`\n` for a newline, `\t` for a tab, etc.), so that a missing or extra newline is
visible.


## Reviewing and accepting changes

When a change of behaviour is intended, the affected exercises fail.  Read their
diffs; if every difference is intended, run the runner again with `--accept`.  It
overwrites the files of the failed exercises with the actual responses.  The
change then shows up in `git diff` as a change of exercise files and is reviewed
and committed like any other change.

A refactoring must not make any exercise fail.

To add an exercise, create the file with the next free number, containing only
the line `$ COMMAND`, and run `tests/run.py TARGET NUMBER --accept`.  The exercise
fails because its response is missing, and `--accept` fills it in.  The new file
must be reviewed before it is committed: an exercise that has not been reviewed is
not an oracle.

To review an exercise, compare its tree with the fixture and check that exactly
the expected change happened, and that the messages and the exit code match.


## Coverage

`--coverage` runs every application under coverage.py in branch mode and prints
the coverage of all modules of `src/czutils`, including the ones that no exercise
reaches.  The report is the quality measure of the test set, like fault coverage
for a circuit test.

Every uncovered branch either gets an exercise or a reason why it can't or needn't
be reached from outside (e.g. `assert False`, defensive code).  There is no fixed
threshold.


## Targets

### hide

Tests the applications `hide` and `uhide`.  The fixture (`hide/fixture.sh`) always
consists of the same 19 entries:

```
..d  .c  .d -> a  .h  .i/  .k -> nowhere  a  b  d/  e/  e/ef  f -> a  g -> nowhere  h  i/  k  r/  r/x  x.
```

| Entries          | Purpose                                                       |
|------------------|---------------------------------------------------------------|
| `a`, `b`         | Plain files.                                                  |
| `.c`, `..d`      | Files hidden once and twice.                                  |
| `x.`             | A file name with a trailing dot.                              |
| `e/`, `e/ef`     | A directory with content.                                     |
| `f -> a`         | A working symlink.                                            |
| `g -> nowhere`   | A dangling symlink.                                           |
| `h`, `.h`        | A file whose hidden name exists as a file.                    |
| `i/`, `.i/`      | A directory whose hidden name exists as a directory.          |
| `k`, `.k -> nowhere` | A file whose hidden name is a dangling symlink.           |
| `d/`, `.d -> a`  | A directory whose hidden name is a symlink to a file.         |
| `r/`, `r/x`      | A read-only directory with a file: renaming or copying inside it fails with an OS error. |

Because of the read-only directory, the tests must run as a normal user: for root,
`chmod` doesn't protect anything, and the exercises that expect an OS error fail.
The runner makes all directories writable again before deleting a fixture.
