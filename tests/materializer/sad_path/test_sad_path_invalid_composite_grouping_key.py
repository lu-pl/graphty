"""Sad path tests for composite grouping keys."""

import re
from typing import NamedTuple

import pytest
from graphty import (
    ConfigDict,
    GroupByColumnNotFoundError,
    InvalidCompositeGroupByError,
    InvalidGroupByError,
    ModelMaterializer,
)
from pydantic import BaseModel, Field

data: list[dict[str, object]] = [
    {"a": 1, "b": "x", "v": 1},
    {"a": 1, "b": "y", "v": 2},
]


class Model1(BaseModel):
    model_config = ConfigDict(group_by=())

    a: int
    v: list[int]


class Model2(BaseModel):
    model_config = ConfigDict(group_by=("a", "a"))

    a: int
    v: list[int]


class Model3(BaseModel):
    model_config = ConfigDict(group_by=("a", "other_a"))

    a: int
    other_a: int = Field(validation_alias="a")
    v: list[int]


class Model4(BaseModel):
    model_config = ConfigDict(group_by=("a", "dne"))

    a: int
    v: list[int]


class Model5(BaseModel):
    model_config = ConfigDict(group_by=("a", "v"))

    a: int
    v: list[int]


class Model6(BaseModel):
    model_config = ConfigDict(group_by=("a", "key"))

    a: int
    key: str = "default"
    v: list[int]


class Model7(BaseModel):
    model_config = ConfigDict(group_by={"a", "b"})  # pyright: ignore[reportArgumentType]

    a: int
    b: str
    v: list[int]


class Parameter(NamedTuple):
    model: type[BaseModel]
    exception: type[Exception]
    match: str
    comment: str = ""


params: list[Parameter] = [
    Parameter(
        model=Model1,
        exception=InvalidCompositeGroupByError,
        match=re.escape("Invalid composite grouping key [] for 'Model1'"),
        comment="An empty composite key is not a key.",
    ),
    Parameter(
        model=Model2,
        exception=InvalidCompositeGroupByError,
        match=re.escape("(alias-resolved: ['a', 'a'])"),
        comment="Duplicate key fields.",
    ),
    Parameter(
        model=Model3,
        exception=InvalidCompositeGroupByError,
        match=re.escape(
            "Invalid composite grouping key ['a', 'other_a'] for 'Model3' "
            "(alias-resolved: ['a', 'a'])"
        ),
        comment="Distinct key fields resolving to the same column.",
    ),
    Parameter(
        model=Model4,
        exception=InvalidGroupByError,
        match=re.escape("Invalid grouping key 'dne' for 'Model4'"),
        comment="Every key element must reference a model field.",
    ),
    Parameter(
        model=Model5,
        exception=InvalidGroupByError,
        match=re.escape("Invalid grouping key 'v' for 'Model5'"),
        comment="Every key element must reference a scalar model field.",
    ),
    Parameter(
        model=Model6,
        exception=GroupByColumnNotFoundError,
        match=re.escape("Grouping key 'key' for 'Model6'"),
        comment="Every key element must resolve to a column in the data.",
    ),
    Parameter(
        model=Model7,
        exception=TypeError,
        match=re.escape("Expected ConfigDict.group_by to be a str or a sequence"),
        comment="Unordered collections are not valid grouping keys.",
    ),
]


@pytest.mark.parametrize("param", params)
def test_sad_path_invalid_composite_grouping_key(param: Parameter) -> None:
    materializer = ModelMaterializer(model=param.model, data=data)

    with pytest.raises(param.exception, match=param.match):
        list(materializer.generate_bindings())
