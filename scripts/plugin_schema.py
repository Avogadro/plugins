#!/usr/bin/env -S uv run --script
# # /// script
# requires-python = ">=3.15"
# dependencies = [
#     "pydantic>=2.14.4",
# ]
# ///
from __future__ import annotations

import json
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field
from pydantic.json_schema import SkipJsonSchema


class BaseWidget(BaseModel):
    label: str | None = Field(
        default=None,
        description="Label for the widget",
    )
    tab: str | None = Field(
        default=None,
        description="The tab that the widget goes in. Required if `tabs` is provided.",
    )
    order: int | None = Field(
        default=None,
        description="The order of the widget relative to other widgets. Zero is the first.",
    )
    toolTip: str | None = Field(
        default=None,
        description="Text to display when the user hovers over the widget",
    )
    hide: bool = Field(
        default=False,
        description="Toggle hiding the widget.",
    )


class TextWidget(BaseWidget):
    type: Literal["text"]
    default: str = Field(default="")


class StringWidget(BaseWidget):
    type: Literal["string"]
    placeholderText: str | None = Field(
        default=None,
        description="Example text for users to see.",
    )
    default: str = Field(default="")


class StringListWidget(BaseWidget):
    type: Literal["stringList"]
    values: list[str] = Field(
        description="List of values in the dropdown",
    )
    default: int | str = Field(
        default=0,
        description="Index of the default value in the `values` list, or the default value as a string",
    )


class IntegerWidget(BaseWidget):
    type: Literal["integer"]
    maximum: int | None = Field(
        default=None,
        description="Maximum value for the spinbox",
    )
    minimum: int | None = Field(
        default=None,
        description="Minimum value for the spinbox",
    )
    prefix: str | None = Field(
        default=None,
        description="Text to display before the number",
    )
    suffix: str | None = Field(
        default=None,
        description="Text to display after the number",
    )
    default: int = Field(default=0)


class FloatWidget(BaseWidget):
    type: Literal["float"]
    maximum: float | None = Field(
        default=None,
        description="Maximum value for the spinbox",
    )
    minimum: float | None = Field(
        default=None,
        description="Minimum value for the spinbox",
    )
    precision: int = Field(
        default=2,
        description="Number of digits after the decimal point",
    )
    prefix: str | None = Field(
        default=None,
        description="Text to display before the number",
    )
    suffix: str | None = Field(
        default=None,
        description="Text to display after the number",
    )
    default: float = Field(default=0.0)


class BooleanWidget(BaseWidget):
    type: Literal["boolean"]
    default: bool = Field(default=False)


class FilepathWidget(BaseWidget):
    type: Literal["filePath"]
    default: str | None = Field(default=None)


class TableWidget(BaseWidget):
    type: Literal["table"]
    headers: list[str] | None = Field(
        default=None,
        description="List of column headers",
    )
    delimiter: str = Field(
        default="\t",
        description="Delimiter for the return value and `defaults` input",
    )
    selectable: bool = Field(
        default=False,
        description="Toggle selecting rows of the table instead of just cells",
    )
    sortable: bool = Field(
        default=False,
        description="Toggle sorting of outputs from table",
    )
    rows: list[list[str]] | None = Field(
        default=None,
        description="Row-wise input of table values",
    )
    columns: list[list[str]] | None = Field(
        default=None,
        description="Column-wise input of table values",
    )
    default: str | None = Field(
        default=None,
        description="Row-wise delimited string of defaults",
    )


class TableEntry(BaseWidget):
    tab: SkipJsonSchema[None] = Field(exclude=True)
    hide: SkipJsonSchema[None] = Field(exclude=True)
    default: SkipJsonSchema[None] = Field(exclude=True)


class StringEntry(TableEntry, StringWidget):
    defaults: list[str] = Field(
        description="List of default values. Sets the length of the row/column",
    )


class StringListEntry(TableEntry, StringListWidget):
    defaults: list[str | int] = Field(
        description="List of default values. Sets the length of the row/column",
    )


class IntegerEntry(TableEntry, IntegerWidget):
    defaults: list[int] = Field(
        description="List of default values. Sets the length of the row/column",
    )


class FloatEntry(TableEntry, FloatWidget):
    defaults: list[float] = Field(
        description="List of default values. Sets the length of the row/column",
    )


class BooleanEntry(TableEntry, BooleanWidget):
    defaults: list[bool] = Field(
        description="List of default values. Sets the length of the row/column",
    )


class FilepathEntry(TableEntry, FilepathWidget):
    defaults: list[str] = Field(
        description="List of default values. Sets the length of the row/column",
    )


Entry = Annotated[
    (
        StringEntry
        | StringListEntry
        | IntegerEntry
        | FloatEntry
        | BooleanEntry
        | FilepathEntry
    ),
    Field(discriminator="type"),
]


class EditableTableWidget(BaseWidget):
    type: Literal["editableTable"]
    columns: dict[str, Entry] | None = Field(
        default=None, description="Columns of the table"
    )
    rows: dict[str, Entry] | None = Field(default=None, description="Rows of the table")


Widget = Annotated[
    (
        TextWidget
        | StringWidget
        | StringListWidget
        | IntegerWidget
        | FloatWidget
        | BooleanWidget
        | FilepathWidget
        | TableWidget
        | EditableTableWidget
    ),
    Field(discriminator="type"),
]


class PluginOptions(BaseModel):
    model_config = ConfigDict(extra="allow")
    tabs: list[str] | None = Field(
        default=None,
        description="List of tab names. If provided, `tab` entry is required on all widgets.",
    )
    __pydantic_extra__: dict[str, Widget] = Field(init=False)


if __name__ == "__main__":
    plugin_options_schema = PluginOptions.model_json_schema()
    with open("plugin_options.schema.json", "w") as handle:
        handle.write(json.dumps(plugin_options_schema, indent=4))
        handle.write("\n")
