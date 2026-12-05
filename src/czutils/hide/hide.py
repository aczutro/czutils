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
Function to hide and "unhide" files.
"""
from collections.abc import Callable
from pathlib import Path

from .clp import Args
from ..lib import czsystem, czuioutput

import os
import shutil


def _newName(filename: str, bHide: bool, bStrict: bool) -> str | None:
    """
    Works out the hidden or "unhidden" version of a file name.

    :param filename: A file name without directory part.
    :param bHide:    If true, hides the name.  If false, unhides it.
    :param bStrict:  As args.strict in hideUnhide.

    :return: The new name, or None if the name is already hidden (in hide mode)
             or not hidden (in unhide mode).
    """
    if bHide:
        if filename[0] != '.' or not bStrict:
            return f".{filename}"
        #if
    else:
        if filename[0] == '.':
            if bStrict:
                return filename.strip('.')
            else:
                return filename[1:]
            #else
        #if
    #else
    return None
#_newName


def _transfer(srcPath: Path, dstPath: Path, bCopy: bool) -> None:
    """
    Renames srcPath to dstPath, or copies it if bCopy is true.  Symlinks are
    copied as symlinks, also inside directories.

    :raises: OSError (incl. shutil.Error)
    """
    if not bCopy:
        srcPath.replace(dstPath)
    elif czsystem.isProperDir(srcPath):
        shutil.copytree(srcPath, dstPath,
                        symlinks=True,
                        ignore_dangling_symlinks=True,
                        )
    else:
        shutil.copy2(srcPath, dstPath,
                     follow_symlinks=False,
                     )
    #else
#_transfer


def _hideOne(src: str,
             args: Args,
             fComplain: Callable[[object], None],
             ) -> bool:
    """
    Hides or "unhides" one file, directory or symlink.

    :param src:       The path as typed by the user.
    :param args:      As in hideUnhide; args.files is ignored.
    :param fComplain: Prints the reason when src is skipped.

    :return: True on success, False if src was skipped.

    :raises: OSError (incl. shutil.Error)
    """
    srcPath = Path(src)

    if srcPath.resolve() in (Path("/"),
                             Path(".").resolve(),
                             Path("..").resolve(),
                             ):
        fComplain(f"you don't want to operate on '{src}'"
                  f"{'' if args.abort else ' -- skipping'}")
        return False
    #if
    if not srcPath.exists(follow_symlinks=False):
        fComplain(f"'{src}' doesn't exist")
        return False
    #if

    oNewName = _newName(srcPath.name, args.hide, args.strict)
    if oNewName is None:
        fComplain(f"'{src}' is {'already' if args.hide else 'not'} hidden")
        return False
    #if
    newName = oNewName

    dstPath = srcPath.parent / newName
    # the destination as the user would have typed it:
    dst = os.path.join(os.path.dirname(src.rstrip(os.sep)), newName)
    if dstPath.exists(follow_symlinks=False) \
            and (args.noOverwrite
                 or czsystem.isProperDir(dstPath)
                 or czsystem.isProperDir(srcPath)):
        skipping = "" if args.abort else f" -- skipping '{src}'"
        fComplain(f"destination '{dst}' already exists{skipping}")
        return False
    #if

    if args.copy and dstPath.is_symlink():
        # replace the link itself instead of copying through it
        dstPath.unlink()
    #if

    _transfer(srcPath, dstPath, args.copy)

    if args.verbose:
        print(f"'{src}' -> '{dst}'")
    #if
    return True
#_hideOne


def hideUnhide(args: Args,
               uiChannel : czuioutput.OutputChannel = czuioutput.DumbOutputChannel(),
               ) -> int:
    """
    Hides or "unhides" files, directories and symlinks.

    :param args:      Contains the following attributes:
                      files:       List of strings: each string is a path to a file,
                                   directory or symlink.
                      bHide:        If true, hides files.  If false, unhides them.
                      copy:        If true, instead of renaming the file, makes a
                                   hidden/unhidden copy.
                      strict:      In hide mode: If true, refuses to "hide hidden
                                   files".
                                   (If false, hiding ".file" means renaming it to
                                   "..file".)
                                   In unhide mode: If true, "completely unhides" files,
                                   i.e. "..file" becomes "file".  (If false, "..file"
                                   becomes ".file".)
                      abort:       If true, aborts on first failure.
                      noOverwrite: If false, silently overwrite target files (but not
                                   directories).
                      verbose:     If true, prints executed rename/copy operations to
                                   sys.stdout.

    :param uiChannel: An output channel for warnings and errors.

    :return: 0 on success, 1 on fail.  Fail means that at least one rename/copy
             operation has failed.

    :raises: ValueError
    :raises: hideUnhide does NOT catch exceptions raised by OS-interacting
             functions like shutil.copy2, shutil.copytree or os.replace.
    """
    if args.hide is None:
        raise ValueError("'args.hide' must not be None")
    #if

    if args.abort:
        fComplain = uiChannel.error
    else:
        fComplain = uiChannel.warning
    #else

    exitCode = 0
    for src in args.files:
        if not _hideOne(src, args, fComplain):
            if args.abort:
                return 1
            #if
            exitCode = 1
        #if
    #for

    return exitCode
#hideUnhide


### aczutro ###################################################################
