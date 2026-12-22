"""Tests for validation aliases on structured fields."""

from typing import Annotated, Literal, NamedTuple

import pytest
from graphty import ConfigDict, ModelMaterializer, Opaque
from inline_snapshot import snapshot
from pydantic import AliasChoices, BaseModel, Field

data: list[dict[str, object]] = [
    {"name": "Ada", "title": "Notes", "kind": "a"},
    {"name": "Ada", "title": "Sketch", "kind": "b"},
    {"name": "Alan", "title": "Paper", "kind": "a"},
]


class Work(BaseModel):
    title: str


class WorkA(BaseModel):
    kind: Literal["a"]
    title: str


class WorkB(BaseModel):
    kind: Literal["b"]
    title: str


class NestedModel(BaseModel):
    work: Work = Field(validation_alias="w")


class NestedModelUnion(BaseModel):
    work: WorkA | WorkB = Field(discriminator="kind", validation_alias="w")


class ListModel(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    works: list[Work] = Field(validation_alias="w")


class ListModelUnion(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    works: list[Annotated[WorkA | WorkB, Field(discriminator="kind")]] = Field(
        validation_alias="w"
    )


class OpaqueField(BaseModel):
    raw: Annotated[dict[str, object], Opaque()] = Field(validation_alias="w")


class NestedModelDefault(BaseModel):
    work: Work = Field(default=Work(title="default"), validation_alias="w")


class ListModelDefault(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    works: list[Work] = Field(default=[], validation_alias="w")


class NestedModelAliasChoices(BaseModel):
    work: Work = Field(validation_alias=AliasChoices("w", "ww"))


class AliasGeneratorModel(BaseModel):
    model_config = ConfigDict(
        group_by="name", alias_generator=lambda field_name: f"author_{field_name}"
    )

    name: str
    work: Work
    works: list[Work]


class WindowedListModel(BaseModel):
    author: ListModel = Field(validation_alias="a")


class Parameter(NamedTuple):
    model: type[BaseModel]
    bindings: list[dict[str, object]]
    model_dump: list[dict[str, object]]
    data: list[dict[str, object]] = data
    comment: str = ""


params: list[Parameter] = [
    Parameter(
        model=NestedModel,
        bindings=snapshot(
            [
                {"w": {"title": "Notes"}},
                {"w": {"title": "Sketch"}},
                {"w": {"title": "Paper"}},
            ]
        ),
        model_dump=snapshot(
            [
                {"work": {"title": "Notes"}},
                {"work": {"title": "Sketch"}},
                {"work": {"title": "Paper"}},
            ]
        ),
    ),
    Parameter(
        model=NestedModelUnion,
        bindings=snapshot(
            [
                {"w": {"kind": "a", "title": "Notes"}},
                {"w": {"kind": "b", "title": "Sketch"}},
                {"w": {"kind": "a", "title": "Paper"}},
            ]
        ),
        model_dump=snapshot(
            [
                {"work": {"kind": "a", "title": "Notes"}},
                {"work": {"kind": "b", "title": "Sketch"}},
                {"work": {"kind": "a", "title": "Paper"}},
            ]
        ),
    ),
    Parameter(
        model=ListModel,
        bindings=snapshot(
            [
                {"name": "Ada", "w": [{"title": "Notes"}, {"title": "Sketch"}]},
                {"name": "Alan", "w": [{"title": "Paper"}]},
            ]
        ),
        model_dump=snapshot(
            [
                {"name": "Ada", "works": [{"title": "Notes"}, {"title": "Sketch"}]},
                {"name": "Alan", "works": [{"title": "Paper"}]},
            ]
        ),
    ),
    Parameter(
        model=ListModelUnion,
        bindings=snapshot(
            [
                {
                    "name": "Ada",
                    "w": [
                        {"kind": "a", "title": "Notes"},
                        {"kind": "b", "title": "Sketch"},
                    ],
                },
                {"name": "Alan", "w": [{"kind": "a", "title": "Paper"}]},
            ]
        ),
        model_dump=snapshot(
            [
                {
                    "name": "Ada",
                    "works": [
                        {"kind": "a", "title": "Notes"},
                        {"kind": "b", "title": "Sketch"},
                    ],
                },
                {"name": "Alan", "works": [{"kind": "a", "title": "Paper"}]},
            ]
        ),
    ),
    Parameter(
        model=OpaqueField,
        bindings=snapshot(
            [
                {"w": {"kind": "a", "title": "Notes", "name": "Ada"}},
                {"w": {"kind": "b", "title": "Sketch", "name": "Ada"}},
                {"w": {"kind": "a", "title": "Paper", "name": "Alan"}},
            ]
        ),
        model_dump=snapshot(
            [
                {"raw": {"kind": "a", "title": "Notes", "name": "Ada"}},
                {"raw": {"kind": "b", "title": "Sketch", "name": "Ada"}},
                {"raw": {"kind": "a", "title": "Paper", "name": "Alan"}},
            ]
        ),
    ),
    Parameter(
        model=NestedModelDefault,
        bindings=snapshot(
            [
                {"w": {"title": "Notes"}},
                {"w": {"title": "Sketch"}},
                {"w": {"title": "Paper"}},
            ]
        ),
        model_dump=snapshot(
            [
                {"work": {"title": "Notes"}},
                {"work": {"title": "Sketch"}},
                {"work": {"title": "Paper"}},
            ]
        ),
        comment=(
            "Check that the binding is keyed by the alias, "
            "so Pydantic does not fall back to the default."
        ),
    ),
    Parameter(
        model=ListModelDefault,
        bindings=snapshot(
            [
                {"name": "Ada", "w": [{"title": "Notes"}, {"title": "Sketch"}]},
                {"name": "Alan", "w": [{"title": "Paper"}]},
            ]
        ),
        model_dump=snapshot(
            [
                {"name": "Ada", "works": [{"title": "Notes"}, {"title": "Sketch"}]},
                {"name": "Alan", "works": [{"title": "Paper"}]},
            ]
        ),
        comment=(
            "Check that the binding is keyed by the alias, "
            "so that Pydantic does not silently yield []."
        ),
    ),
    Parameter(
        model=NestedModelAliasChoices,
        bindings=snapshot(
            [
                {"w": {"title": "Notes"}},
                {"w": {"title": "Sketch"}},
                {"w": {"title": "Paper"}},
            ]
        ),
        model_dump=snapshot(
            [
                {"work": {"title": "Notes"}},
                {"work": {"title": "Sketch"}},
                {"work": {"title": "Paper"}},
            ]
        ),
        comment=(
            "No choice is a column, so AliasMap falls back to the first choice 'w'; "
            "this emulates Pydantic-native behavior."
        ),
    ),
    Parameter(
        model=AliasGeneratorModel,
        data=[{"author_name": "Ada", "title": "Notes"}],
        bindings=snapshot(
            [
                {
                    "author_name": "Ada",
                    "author_work": {"title": "Notes"},
                    "author_works": [{"title": "Notes"}],
                }
            ]
        ),
        model_dump=snapshot(
            [{"name": "Ada", "work": {"title": "Notes"}, "works": [{"title": "Notes"}]}]
        ),
        comment="Structured fields aliased through an alias generator (RDFProxy #331).",
    ),
    Parameter(
        model=WindowedListModel,
        bindings=snapshot(
            [
                {"a": {"name": "Ada", "w": [{"title": "Notes"}, {"title": "Sketch"}]}},
                {"a": {"name": "Ada", "w": [{"title": "Notes"}, {"title": "Sketch"}]}},
                {"a": {"name": "Alan", "w": [{"title": "Paper"}]}},
            ]
        ),
        model_dump=snapshot(
            [
                {
                    "author": {
                        "name": "Ada",
                        "works": [{"title": "Notes"}, {"title": "Sketch"}],
                    }
                },
                {
                    "author": {
                        "name": "Ada",
                        "works": [{"title": "Notes"}, {"title": "Sketch"}],
                    }
                },
                {"author": {"name": "Alan", "works": [{"title": "Paper"}]}},
            ]
        ),
        comment="The list field is windowed (implode/over) instead of aggregated.",
    ),
]


@pytest.mark.parametrize("param", params)
def test_materializer_structured_field_aliases(param: Parameter) -> None:
    materializer = ModelMaterializer(model=param.model, data=param.data)

    bindings: list[dict[str, object]] = list(materializer.generate_bindings())
    model_dump: list[dict[str, object]] = [
        model.model_dump() for model in materializer.generate_models()
    ]

    assert bindings == param.bindings
    assert model_dump == param.model_dump
