"""Tests for fields sharing a binding key and requiring the same value."""

from typing import NamedTuple

import pytest
from graphty import ConfigDict, ModelMaterializer
from inline_snapshot import snapshot
from pydantic import AliasChoices, BaseModel, Field

data: list[dict[str, object]] = [
    {"name": "Ada", "title": "Notes", "value": 1},
    {"name": "Ada", "title": "Sketch", "value": 2},
    {"name": "Alan", "title": "Paper", "value": 3},
]


class AliasModel(BaseModel):
    x: int = Field(alias="value")
    y: int = Field(alias="value")


class ValidationAliasModel(BaseModel):
    value: int
    y: int = Field(validation_alias="value")


class AliasChoicesModel(BaseModel):
    x: int = Field(validation_alias=AliasChoices("v", "value"))
    y: int = Field(validation_alias="value")


class GroupingColumnModel(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    label: str = Field(validation_alias="name")


class GroupedScalarModel(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    title: str
    first_title: str = Field(validation_alias="title")


class GroupedListModel(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    titles: list[str] = Field(validation_alias="title")
    works: list[str] = Field(validation_alias="title")


class Work(BaseModel):
    title: str
    label: str = Field(validation_alias="title")


class NestedModel(BaseModel):
    work: Work


class WindowedListModel(BaseModel):
    author: GroupedListModel


class Parameter(NamedTuple):
    model: type[BaseModel]
    bindings: list[dict[str, object]]
    model_dump: list[dict[str, object]]
    data: list[dict[str, object]] = data
    comment: str = ""


params: list[Parameter] = [
    Parameter(
        model=AliasModel,
        bindings=snapshot([{"value": 1}, {"value": 2}, {"value": 3}]),
        model_dump=snapshot([{"x": 1, "y": 1}, {"x": 2, "y": 2}, {"x": 3, "y": 3}]),
    ),
    Parameter(
        model=ValidationAliasModel,
        bindings=snapshot([{"value": 1}, {"value": 2}, {"value": 3}]),
        model_dump=snapshot(
            [{"value": 1, "y": 1}, {"value": 2, "y": 2}, {"value": 3, "y": 3}]
        ),
    ),
    Parameter(
        model=AliasChoicesModel,
        bindings=snapshot([{"value": 1}, {"value": 2}, {"value": 3}]),
        model_dump=snapshot([{"x": 1, "y": 1}, {"x": 2, "y": 2}, {"x": 3, "y": 3}]),
        comment="'v' is not a column, so both fields resolve to 'value'.",
    ),
    Parameter(
        model=GroupingColumnModel,
        bindings=snapshot([{"name": "Ada"}, {"name": "Alan"}]),
        model_dump=snapshot(
            [{"name": "Ada", "label": "Ada"}, {"name": "Alan", "label": "Alan"}]
        ),
        comment="A scalar field sharing the grouping column is skipped with the key.",
    ),
    Parameter(
        model=GroupedScalarModel,
        bindings=snapshot(
            [{"name": "Ada", "title": "Notes"}, {"name": "Alan", "title": "Paper"}]
        ),
        model_dump=snapshot(
            [
                {"name": "Ada", "title": "Notes", "first_title": "Notes"},
                {"name": "Alan", "title": "Paper", "first_title": "Paper"},
            ]
        ),
        comment="Both fields reduce the same column with Reduce().",
    ),
    Parameter(
        model=GroupedListModel,
        bindings=snapshot(
            [
                {"name": "Ada", "title": ["Notes", "Sketch"]},
                {"name": "Alan", "title": ["Paper"]},
            ]
        ),
        model_dump=snapshot(
            [
                {
                    "name": "Ada",
                    "titles": ["Notes", "Sketch"],
                    "works": ["Notes", "Sketch"],
                },
                {"name": "Alan", "titles": ["Paper"], "works": ["Paper"]},
            ]
        ),
        comment="Both fields collect the same column with Collect().",
    ),
    Parameter(
        model=NestedModel,
        bindings=snapshot(
            [
                {"work": {"title": "Notes"}},
                {"work": {"title": "Sketch"}},
                {"work": {"title": "Paper"}},
            ]
        ),
        model_dump=snapshot(
            [
                {"work": {"title": "Notes", "label": "Notes"}},
                {"work": {"title": "Sketch", "label": "Sketch"}},
                {"work": {"title": "Paper", "label": "Paper"}},
            ]
        ),
        comment="Shared keys are deduplicated within structs.",
    ),
    Parameter(
        model=WindowedListModel,
        bindings=snapshot(
            [
                {"author": {"name": "Ada", "title": ["Notes", "Sketch"]}},
                {"author": {"name": "Ada", "title": ["Notes", "Sketch"]}},
                {"author": {"name": "Alan", "title": ["Paper"]}},
            ]
        ),
        model_dump=snapshot(
            [
                {
                    "author": {
                        "name": "Ada",
                        "titles": ["Notes", "Sketch"],
                        "works": ["Notes", "Sketch"],
                    }
                },
                {
                    "author": {
                        "name": "Ada",
                        "titles": ["Notes", "Sketch"],
                        "works": ["Notes", "Sketch"],
                    }
                },
                {"author": {"name": "Alan", "titles": ["Paper"], "works": ["Paper"]}},
            ]
        ),
        comment="Shared keys are deduplicated for windowed list fields.",
    ),
]


@pytest.mark.parametrize("param", params)
def test_materializer_shared_binding_keys(param: Parameter) -> None:
    materializer = ModelMaterializer(model=param.model, data=param.data)

    bindings: list[dict[str, object]] = list(materializer.generate_bindings())
    model_dump: list[dict[str, object]] = [
        model.model_dump() for model in materializer.generate_models()
    ]

    assert bindings == param.bindings
    assert model_dump == param.model_dump
