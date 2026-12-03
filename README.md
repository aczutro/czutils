# czutils

A "universal" Python library and a collection of useful command line utilities.

Copyright (C) 2005 - present  Alexander Czutro <github@czutro.ch>

This program is free software: you can redistribute it and/or modify it under
the terms of the GNU General Public Licence as published by the Free Software
Foundation, either version 3 of the Licence or (at your option) any later
version.

For more details, see the provided licence file or
<http://www.gnu.org/licenses>.


## Description

This package comprises a "universal" Python library meant to extend the Python
Standard Library.  In addition, it comprises a set of command-line utilities
created according to the Unix philosophy of having a small separate utility for
each task.  Each utility can do only one thing, but it does that one thing well
and efficiently.  These are handy helpers for people who prefer to manage their
files using the command line instead of a graphical front-end.


### The universal library

The **universal library** is implemented in subpackage `lib`.  The following
modules are currently available:

|               |                                                                           |
|--------------:|:--------------------------------------------------------------------------|
|      `czcode` | Help functions for code generation.                                       |
|  `cziterable` | Generic functions to search in iterables.                                 |
|  `czuioutput` | A simple system to output messages intended for the user.                 |
|      `czmath` | Mathematics library.                                                      |
|   `czoutline` | A document formatter for text displayed on a monospace-text-based medium. |
|  `czstrutils` | String manipulation functions.                                            |
|    `czsystem` | Help functions related to the (operating) system.                         |
|      `cztext` | Functions to format long texts and to colourise strings.                  |
| `czthreading` | Base classes for asynchronous components that run in their own thread.    |
|      `cztime` | An easy-to-use timer.                                                     |

The command-line application `czutils-demo` provides usage examples.


### The application library

The following table lists the currently available applications.  The first
column lists the application names for command-line use, and the second column
lists the corresponding module for integration into Python applications.

|                |              |                                                            |
|---------------:|-------------:|:-----------------------------------------------------------|
| `czutils-demo` |       `demo` | Demo application to illustrate the library's capabilities. |
|       `czmake` |     `czmake` | Turns a plain list of commands into a Makefile.            |
|         `hide` |       `hide` | Hides files (prepends a dot to their names).               |
|        `uhide` |       `hide` | "Unhides" files (removes leading dots from their names).   |
|   `textformat` | `textformat` | Formats text-based documents for display on the terminal.  |

All applications provide help when invoked with the `--help` option.  Some also
provide a `--long-help` option which produces output similar to a manpage.


## Changelog

### 1.0.0

Initial release.

* Modules `utils.czcode`, `utils.czlogging` and `utils.czsystem`.
* Module `app.hide`, with the command-line applications `hide` and `uhide`.

### 1.1.0

* New module `app.czmake`, with the command-line application `czmake`.

### 1.2.0

* New modules `utils.cziterable`, `utils.czstring` and `utils.cztime`.
* New module `app.fill`, with the command-line application `fill`.
* `czmake` now also reads from STDIN if no `-` is given.

### 1.3.0

* New modules `utils.czoutline` and `utils.cztext`.
* Removed module `utils.czstring`.
* Removed module `app.fill`.  Its functionality moved to `utils.czoutline`, `utils.cztext` and
  the new module `app.textformat`.
* Renamed the command-line application `fill` to `textformat`, which can also format
  documents written in `czoutline`'s mark-up.
* New command-line application `czutils-demo`.
* Improved the command-line parsing of `czmake` and `hide`.

### 1.4.0

* Renamed `czlogging.LogLevel` to `czlogging.LoggingLevel` and `czlogging.LogChannel` to
  `czlogging.LoggingChannel`.
* New logging level `SILENT`.
* Each `LoggingChannel` instance can now have its own logging level.
* Logging messages can now be coloured.
* New module `utils.czthreading`.
* New function `czsystem.resolveAbsPath`.
* Modules `czthreading` and `czsystem` now each have a module-wide logger, whose logging
  level is set with the module's function `setLoggingOptions`.
* New `czlogging` demo in `czutils-demo`.

### 1.4.1

* New module `utils.czmath`.
* New module `utils.czstrutils`, with the function `grep`.
* New functions `filenameSplit` and `isHidden`, and new class `SystemCaller`, in module
  `czsystem`.
* `czoutline` and `textformat` now support ordered, unordered and dictionary lists.
* Fixed the detection of `-` (read from STDIN) in `czmake`.
