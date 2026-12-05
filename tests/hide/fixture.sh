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
#
# Fixture for the hide/uhide scenarios.  Run by tests/run.py in a fresh, empty
# directory before each scenario.

set -e

# plain files, one already hidden, one hidden twice, one with a trailing dot
echo a > a
echo b > b
echo c > .c
echo d > ..d
echo x > x.

# a directory with content
mkdir e
echo ee > e/ef

# a working and a dangling symlink
ln -s a f
ln -s nowhere g

# destination exists: a file, a directory
echo h > h
echo H > .h
mkdir i .i

# destination is a dangling symlink
echo k > k
ln -s nowhere .k

# directory whose destination is a symlink to a file
mkdir d
ln -s a .d

# a read-only directory: renaming or copying inside it fails with an OS error
mkdir r
echo r > r/x
chmod 555 r

### aczutro ###################################################################
