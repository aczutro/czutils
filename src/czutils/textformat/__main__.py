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
Command-line application to format text in a variety of ways.
"""

from .clp import CommandLineParser
from .textformat import textFormat
from ..lib import czuioutput

import pprint
import logging
import os
import sys


def main():
    """
    Main routine for command-line app 'textformat'.
    """
    logging.basicConfig(level=logging.CRITICAL)
    uiout = czuioutput.CommandLineChannel()

    CLP = CommandLineParser()
    args = CLP.parseCommandLine()
    logging.info(pprint.pformat(args))

    try:
        print(textFormat(sys.stdin.read(),
                         args
                         )
              )
        sys.stdout.flush()  # so that a broken pipe is raised here
    except ValueError as e:
        uiout.error(e)
        sys.exit(1)
    except BrokenPipeError:
        # nobody reads our output any more: end silently, like GNU filters.
        # Redirect stdout to /dev/null so that Python's final flush at exit
        # doesn't fail a second time.
        devnull = os.open(os.devnull, os.O_WRONLY)
        os.dup2(devnull, sys.stdout.fileno())
        sys.exit(1)
    except OSError as e:
        uiout.error(e)
        sys.exit(2)
    #except

    sys.exit(0)
#main


if __name__ == '__main__':
    main()
#if


### aczutro ###################################################################
