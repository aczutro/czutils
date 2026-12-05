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
A "universal" Python library and a collection of useful command line utilities.
"""

from .lib import czsystem


__project__ = __package__ or __name__
__version__ = czsystem.packageVersion(__file__)

__author__ = "Alexander Czutro <github@czutro.ch>"

### aczutro ###################################################################
