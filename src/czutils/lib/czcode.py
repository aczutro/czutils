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

"""Coding helpers."""


def autoStr(cls):
    """
    Decorator: auto-generates __str__ method for the given class.
    """
    cls.__str__ = lambda self : \
        f"{type(self).__name__} {{ " \
        f"{', '.join(f'{key} = {value}' for key, value in vars(self).items())} }}"
    return cls
#autoStr


### aczutro ###################################################################
