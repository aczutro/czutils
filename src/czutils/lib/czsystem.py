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

"""Help functions related to the (operating) system."""

import importlib.metadata
import logging
import re
import subprocess
import sys
import tomllib
from pathlib import Path


_logger = logging.getLogger(__name__)


def appName() -> str:
    """
    :return: the basename of the command that started the running application.
    """
    if len(sys.argv):
        return Path(sys.argv[0]).name
    else:
        return ""
    #else
#appName


def _normalised(project: str) -> str:
    """
    :return: project's name normalised as by PEP 503, so that e.g. "foo-bar",
             "foo_bar" and "Foo.Bar" compare equal.
    """
    return re.sub(r"[-_.]+", "-", project).lower()
#_normalised


def packageVersion(initFile: str|Path) -> str:
    """
    Works out the version of the running code of a project with the layout
    PROJECT/pyproject.toml, PROJECT/src/PACKAGE/__init__.py, where PACKAGE is
    the project's name (with '_' for '-').

    :param initFile: The __init__.py of the calling project's top-level
                     package, i.e. its __file__.

    :return: When running from the source tree (pyproject.toml two levels above
             initFile's directory, with the project's [tool.poetry] name), the
             [tool.poetry] version in pyproject.toml followed by " (src)",
             e.g. "1.4.1 (src)": the source may differ from the release of the
             same number if the version hasn't been bumped yet.  Otherwise the
             version of the installed package.  "0.0.0" if neither is
             available.
    """
    packageDir = Path(initFile).resolve().parent
    project = packageDir.name
    pyproject = packageDir.parents[1] / "pyproject.toml"
    if pyproject.is_file():
        with pyproject.open("rb") as f:
            poetry = tomllib.load(f).get("tool", {}).get("poetry", {})
        #with
        if _normalised(str(poetry.get("name", ""))) == _normalised(project) \
                and "version" in poetry:
            return f"{poetry['version']} (src)"
        #if
    #if
    try:
        return importlib.metadata.version(project)
    except importlib.metadata.PackageNotFoundError:
        return "0.0.0"
    #except
#packageVersion


def isProperDir(directory: str|Path) -> bool:
    """
    :param directory: path to a directory

    :return: True iff directory is an actual directory, and not just a
             soft link to a directory.
    """
    directory = Path(directory)
    return directory.is_dir() and not directory.is_symlink()
#isProperDir


def isHidden(path: str|Path) -> bool:
    """
    :return: True if the filename given by path is hidden (i.e. the base name
             starts with dot.
    """
    if isinstance(path, str) and path == "":
        raise ValueError
    #if

    return Path(path).name.startswith(".")
#isHidden


class SystemCallError(Exception):
    """
    Raised by SystemCaller.call when the sub-process fails.  The message is the
    sub-process's stderr.
    """
#SystemCallError


class SystemCaller:
    """
    Executes sub-processes non-interactively and saves their stdout and stderr.
    """
    def __init__(self, exceptionOnFailure: bool):
        """
        :param exceptionOnFailure: If true, call() raises a SystemCallError if
                                   the sub-process fails.  Else, call() returns
                                   the sub-process's return code.
        """
        self._stdout = ""
        self._stderr = ""
        self._doRaise = exceptionOnFailure
    #__init__


    def stdout(self) -> str:
        """
        :return: the stdout of the last sub-process executed by call(), or ""
                 if call() hasn't been called yet.
        """
        return self._stdout
    #stdout


    def stderr(self) -> str:
        """
        :return: the stderr of the last sub-process executed by call(), or ""
                 if call() hasn't been called yet.
        """
        return self._stderr
    #stderr


    def call(self, args: list) -> int:
        """
        Executes a sub-process and waits for it to finish.  Afterwards, its
        output is available through stdout() and stderr().

        :param args: the command line: the program, followed by its arguments.

        :return: the sub-process's return code.

        :raises SystemCallError: if the sub-process fails and this SystemCaller
                                 was created with exceptionOnFailure=True.
        """
        with subprocess.Popen(args,
                              stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE) as P:
            stdout, stderr = P.communicate()
        #with
        self._stdout = stdout.decode(errors="ignore")
        self._stderr = stderr.decode(errors="ignore")
        if P.returncode:
            _logger.warning("'%s' returned %d", " ".join(args), P.returncode)
            if self._doRaise:
                raise SystemCallError(self._stderr)
            #if
        #if
        return P.returncode
    #call

#SystemCaller


### aczutro ###################################################################
