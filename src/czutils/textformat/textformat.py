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

import io
from dataclasses import dataclass
from typing import Literal

from ..lib import czoutline, cztext


type Alignment = Literal["l", "r", "c"]


@dataclass(frozen=True)
class AlignConfig:
    """Align lines to the left, right or centre, preserving line breaks."""
    align: Alignment = "l"
#AlignConfig


@dataclass(frozen=True)
class FillConfig:
    """Wrap and align text, preserving paragraph breaks."""
    lineWidth: int
    align: Alignment = "l"
#FillConfig


@dataclass(frozen=True)
class OutlineConfig:
    """Format Outliner markup with the given indentation and styles."""
    lineWidth: int
    lvlWidth: int = 4
    processComments: bool = False
    printComments: bool = False
    boldHeadings: bool = True
#OutlineConfig


def textFormat(text: str, config: AlignConfig | FillConfig | OutlineConfig) -> str:
    """
    Format text according to the selected mode.

    :param text: Input text.
    :param config: Settings for alignment, paragraph filling or Outliner markup.
    :returns: The formatted text.
    :raises: ValueError for an unknown configuration.
    """
    match config:
        case AlignConfig():
            lines = text.splitlines()
            return '\n'.join(cztext.align(lines, config.align, collapseSpaces=True))

        case FillConfig():
            lines = []
            for par in cztext.paragraphy(text):
                lines.extend(cztext.fill(par, lineWidth=config.lineWidth))
                lines.append("")
            #for
            if lines:
                lines.pop()
            #if
            return '\n'.join(cztext.align(lines, config.align,
                                          tabWidth=0,  # fill already handled tabs
                                          collapseSpaces=False,
                                          ))

        case OutlineConfig():
            stream = io.StringIO()
            style = czoutline.Style
            title = style.BOLD_TITLE if config.boldHeadings else style.TITLE
            OL = czoutline.Outliner(stream=stream,
                                    lineWidth=config.lineWidth,
                                    lvlWidth=config.lvlWidth,
                                    processComments=config.processComments,
                                    printComments=config.printComments,
                                    h1Style=(style.BOLD_YELLING if config.boldHeadings
                                             else style.YELLING),
                                    h2Style=title,
                                    h3Style=title,
                                    bulletStyle=style.BOLD if config.boldHeadings else style.NORMAL,
                                    )
            OL.write(text)
            return stream.getvalue()

        case _:
            raise ValueError("Expected AlignConfig, FillConfig or OutlineConfig")
    #match
#textFormat


### aczutro ###################################################################
