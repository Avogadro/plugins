#!/usr/bin/env -S uv run --script
# # /// script
# requires-python = ">=3.15"
# dependencies = [
#     "pydantic>=2.14.4",
# ]
# ///
from __future__ import annotations

import json
from re import Pattern
from typing import Annotated, Literal

from pydantic import BaseModel, Field, RootModel


class BaseHighlightRule(BaseModel):
    caseSensitive: bool = Field(
        default=True,
        description="Make the pattern match case-sensitively.",
    )


class RegexpRule(BaseHighlightRule):
    regexp: Pattern = Field(
        ...,
        description="Regular expression.",
        examples=[
            r"\b(STO-[0-9]*G)\s",
            r"\s([-\+]?[\.0-9]+(?:[eEdD][-\+]?[\.0-9]+)?)\b",
        ],
    )


class WildcardRule(BaseHighlightRule):
    wildcard: str = Field(
        ...,
        description="Unix-style glob pattern.",
        examples=["CPCM(*)", "wB97X*"],
    )


class StringRule(BaseHighlightRule):
    string: str = Field(
        ...,
        description="A string literal.",
        examples=["def2-TZVPPD", "wB97M-V"],
    )


class PresetFormat(BaseModel):
    preset: (
        Literal[
            "title",
            "keyword",
            "property",
            "num_literal",
            "str_literal",
            "comment",
            "method",
            "basis",
            "block",
        ]
        | None
    ) = Field(
        default=None,
        description="One of the existing presets for coloring.",
    )


RGBVal = Annotated[int, Field(ge=0, le=255)]


class CustomFormat(BaseModel):
    foreground: list[RGBVal] | None = Field(
        default=None,
        description="3 integers 0-255 representing R, G, and B values",
        examples=[[50, 205, 50]],
        min_length=3,
        max_length=3,
    )
    background: list[RGBVal] | None = Field(
        default=None,
        description="3 integers 0-255 representing R, G, and B values",
        examples=[[0, 255, 0]],
        min_length=3,
        max_length=3,
    )
    attributes: list[Literal["bold", "italic", "underline"]] | None = Field(
        default=None,
        description="Additional text attributes to add to the matched text",
        examples=[["bold", "italic"], ["italic", "underline"]],
        max_length=3,
        min_length=0,
    )
    family: str | None = Field(
        default=None,
        description="Font family name. Note that this may break if your font is not available on another OS",
    )


class HighlightRule(BaseModel):
    format: PresetFormat | CustomFormat = Field(
        ...,
        examples=[
            PresetFormat(preset="keyword"),
            CustomFormat(
                foreground=[50, 205, 50],
                attributes=["bold", "italic"],
                family="Arial",
            ),
        ],
    )
    patterns: list[RegexpRule | WildcardRule | StringRule]


class HighlightStyle(BaseModel):
    rules: list[HighlightRule] = Field(
        ...,
        description="List of rules for the given highlight style",
        examples=[
            HighlightRule(
                format=PresetFormat(preset="keyword"),
                patterns=[
                    RegexpRule(regexp=r"\b(DEFGRID[123]{1})\s", caseSensitive=False),
                    RegexpRule(regexp=r"\b(PrintMOs)\s", caseSensitive=False),
                    RegexpRule(regexp=r"\b(PrintBasis)\s", caseSensitive=False),
                ],
            ),
            HighlightRule(
                format=PresetFormat(preset="num_literal"),
                patterns=[
                    RegexpRule(regexp=r"\s([-\+]?[\.0-9]+(?:[eEdD][-\+]?[\.0-9]+)?)\b"),
                ],
            ),
        ],
    )


PluginSyntax = RootModel[dict[Literal["default"] | str, HighlightStyle]]


if __name__ == "__main__":
    plugin_syntax_schema = PluginSyntax.model_json_schema()
    # For the tombi toml LSP
    plugin_syntax_schema["x-tombi-string-formats"] = ["regex"]
    with open("plugin_syntax.schema.json", "w") as handle:
        handle.write(json.dumps(plugin_syntax_schema, indent=4))
        handle.write("\n")
