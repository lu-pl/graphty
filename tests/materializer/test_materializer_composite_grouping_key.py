"""Tests for composite grouping keys, i.e. ConfigDict.group_by with a sequence of fields."""

from typing import NamedTuple

import pytest
from graphty import ConfigDict, ModelMaterializer
from pydantic import BaseModel, Field

data: list[dict[str, object]] = [
    {"a": 1, "b": "x", "v": 1},
    {"a": 1, "b": "x", "v": 2},
    {"a": 1, "b": "y", "v": 3},
    {"a": 2, "b": "x", "v": 4},
]


class Model1(BaseModel):
    model_config = ConfigDict(group_by=("a", "b"))

    a: int
    b: str
    v: list[int]


class Model2(BaseModel):
    model_config = ConfigDict(group_by=["b", "a"])

    a: int
    b: str
    v: list[int]


class Model3(BaseModel):
    model_config = ConfigDict(group_by=("a",))

    a: int
    v: list[int]


class Model4(BaseModel):
    model_config = ConfigDict(group_by=("key_a", "b"))

    key_a: int = Field(validation_alias="a")
    b: str
    v: list[int]


class Model5(BaseModel):
    model_config = ConfigDict(group_by=("a", "b"))

    a: int = Field(exclude=True)
    b: str = Field(exclude=True)
    v: list[int]


class Inner(BaseModel):
    model_config = ConfigDict(group_by=("a", "b"))

    b: str
    a: int
    vs: list[int] = Field(validation_alias="v")


class Model6(BaseModel):
    model_config = ConfigDict(group_by="a")

    a: int
    inner: list[Inner]


class Model7(BaseModel):
    model_config = ConfigDict(group_by=("a", "b"))

    a: int
    b: str
    v: int


class CompositeGroupByParameter(NamedTuple):
    model: type[BaseModel]
    expected: list[dict[str, object]]
    comment: str = ""


composite_ab: list[dict[str, object]] = [
    {"a": 1, "b": "x", "v": [1, 2]},
    {"a": 1, "b": "y", "v": [3]},
    {"a": 2, "b": "x", "v": [4]},
]

params: list[CompositeGroupByParameter] = [
    CompositeGroupByParameter(
        model=Model1,
        expected=composite_ab,
        comment="Composite key given as a tuple.",
    ),
    CompositeGroupByParameter(
        model=Model2,
        expected=composite_ab,
        comment="Composite key given as a list; key order does not affect grouping.",
    ),
    CompositeGroupByParameter(
        model=Model3,
        expected=[{"a": 1, "v": [1, 2, 3]}, {"a": 2, "v": [4]}],
        comment="A 1-tuple behaves like a plain str grouping key.",
    ),
    CompositeGroupByParameter(
        model=Model4,
        expected=[
            {"key_a": 1, "b": "x", "v": [1, 2]},
            {"key_a": 1, "b": "y", "v": [3]},
            {"key_a": 2, "b": "x", "v": [4]},
        ],
        comment="Key fields are alias-resolved individually.",
    ),
    CompositeGroupByParameter(
        model=Model5,
        expected=[{"v": [1, 2]}, {"v": [3]}, {"v": [4]}],
        comment="Key fields can be excluded from the dump.",
    ),
    CompositeGroupByParameter(
        model=Model6,
        expected=[
            {
                "a": 1,
                "inner": [
                    {"b": "x", "a": 1, "vs": [1, 2]},
                    {"b": "y", "a": 1, "vs": [3]},
                ],
            },
            {"a": 2, "inner": [{"b": "x", "a": 2, "vs": [4]}]},
        ],
        comment="Composite key of a nested aggregated model.",
    ),
    CompositeGroupByParameter(
        model=Model7,
        expected=[
            {"a": 1, "b": "x", "v": 1},
            {"a": 1, "b": "y", "v": 3},
            {"a": 2, "b": "x", "v": 4},
        ],
        comment="Scalar non-key fields are reduced per composite group.",
    ),
]


@pytest.mark.parametrize("param", params)
def test_materializer_composite_grouping_key(param: CompositeGroupByParameter) -> None:
    materializer = ModelMaterializer(model=param.model, data=data)
    model_dump: list[dict[str, object]] = [
        model.model_dump() for model in materializer.generate_models()
    ]

    assert model_dump == param.expected
