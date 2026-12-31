"""Sad path tests for fields resolving to the same output name with differing expressions."""

from typing import Annotated, Literal, NamedTuple

import pytest
from graphty import ConfigDict, DuplicateOutputNameError, ModelMaterializer, Reduce
from pydantic import BaseModel, Field

data: list[dict[str, object]] = [
    {"name": "Ada", "title": "Notes", "kind": "a"},
    {"name": "Ada", "title": "Sketch", "kind": "a"},
]


class Work(BaseModel):
    title: str


class StructuredVsScalar(BaseModel):
    name: str
    work: Work = Field(validation_alias="name")


class StructuredVsGroupingKey(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    work: Work = Field(validation_alias="name")


class ListVsGroupingKey(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    names: list[str] = Field(validation_alias="name")


class ScalarVsList(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    title: str
    titles: list[str] = Field(validation_alias="title")


class DifferingReductions(BaseModel):
    model_config = ConfigDict(group_by="name")

    name: str
    first_title: str = Field(validation_alias="title")
    last_title: Annotated[str, Reduce("last")] = Field(validation_alias="title")


class GroupedWork(BaseModel):
    model_config = ConfigDict(group_by="title")

    title: str
    titles: list[str] = Field(validation_alias="title")


class Windowed(BaseModel):
    work: GroupedWork


class MemberA(BaseModel):
    kind: Literal["a"]
    name: str
    work: Work = Field(validation_alias="name")


class MemberB(BaseModel):
    kind: Literal["b"]


class UnionMember(BaseModel):
    member: MemberA | MemberB = Field(discriminator="kind")


class Parameter(NamedTuple):
    model: type[BaseModel]
    error_model: type[BaseModel]
    output_name: str
    comment: str = ""


params: list[Parameter] = [
    Parameter(
        model=StructuredVsScalar,
        error_model=StructuredVsScalar,
        output_name="name",
        comment="A structured field keyed like a scalar column.",
    ),
    Parameter(
        model=StructuredVsGroupingKey,
        error_model=StructuredVsGroupingKey,
        output_name="name",
        comment="The grouping column is emitted by group_by and takes part in the check.",
    ),
    Parameter(
        model=ListVsGroupingKey,
        error_model=ListVsGroupingKey,
        output_name="name",
        comment="A list of scalars aliased to the grouping column.",
    ),
    Parameter(
        model=ScalarVsList,
        error_model=ScalarVsList,
        output_name="title",
        comment="A scalar and a list of scalars on the same column.",
    ),
    Parameter(
        model=DifferingReductions,
        error_model=DifferingReductions,
        output_name="title",
        comment="Same column, differing reductions.",
    ),
    Parameter(
        model=Windowed,
        error_model=GroupedWork,
        output_name="title",
        comment="Collision in a windowed nested model.",
    ),
    Parameter(
        model=UnionMember,
        error_model=MemberA,
        output_name="name",
        comment="Collision in a discriminated union member.",
    ),
]


@pytest.mark.parametrize("param", params)
def test_sad_path_duplicate_output_name(param: Parameter) -> None:
    materializer = ModelMaterializer(model=param.model, data=data)

    with pytest.raises(DuplicateOutputNameError) as exc_info:
        materializer.plan()

    assert exc_info.value.model is param.error_model
    assert exc_info.value.output_name == param.output_name
