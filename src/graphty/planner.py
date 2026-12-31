from collections import Counter
from collections.abc import Callable, Iterator
from functools import cached_property, reduce
from itertools import chain
from types import UnionType
from typing import (
    Annotated,
    MutableMapping,
    cast,
    get_args,
    get_origin,
)

import polars as pl
from polars.expr.meta import ExprMetaNameSpace
from pydantic import BaseModel, Discriminator, Tag
from pydantic.fields import FieldInfo
from typing_extensions import TypeForm, get_annotations

from graphty.utils.aggregation import Aggregation, Collect, Reduce
from graphty.utils.alias_map import AliasMap
from graphty.utils.exceptions import (
    DuplicateOutputNameError,
    MissingDiscriminatorError,
    MissingGroupByError,
)
from graphty.utils.model_info import ModelInfo, ModelInfoRegistry
from graphty.utils.type_utils import (
    de_annotate,
    get_metadata,
    is_parametrized_list_static_type,
    is_pydantic_model_static_type,
    is_pydantic_model_union_static_type,
)
from graphty.utils.types import Opaque


class ModelUnionDispatch:
    def __init__(
        self,
        type_form: TypeForm,
        discriminator: str | Callable | None,
        planner: "LazyFramePlanner",
    ) -> None:
        self.type_form = type_form
        self.discriminator = discriminator
        self.planner = planner

        self.model_members: list[type[BaseModel]] = [
            member
            for member in get_args(de_annotate(self.type_form))
            if is_pydantic_model_static_type(member)
        ]
        self.model_union_members: list[UnionType] = [
            member
            for member in get_args(de_annotate(self.type_form))
            if is_pydantic_model_union_static_type(member)
        ]

    def compute_model_expr(self) -> pl.Expr:
        match self.model_members, self.model_union_members:
            case [model], []:
                return self.planner._build_model_struct(model=model)

        whens = self._compute_whens()
        when, *rest_whens = whens

        return reduce(
            lambda x, y: y.otherwise(x),
            rest_whens,
            when.otherwise(None),
        )

    def _compute_whens(self) -> list["pl.When"]:
        return [
            *self._compute_model_whens(),
            *self._compute_model_union_whens(),
        ]

    def _compute_model_whens(self) -> list["pl.When"]:
        if not self.model_members:
            return []

        # Fields without a column in the data are forwarded to Pydantic (defaults/required);
        # an empty projection falls back to all base columns, mirroring _build_model_struct.
        union_projection: set[str] = (
            reduce(
                set.union,
                [
                    self.planner.model_registry[member].model_projection
                    for member in self.model_members
                ],
            ).intersection(self.planner._base_cols)
        ) or self.planner._base_cols

        discriminator: Discriminator = self._resolve_discriminator()
        discriminator_value: str | Callable = discriminator.discriminator

        match discriminator_value:
            case str():
                discriminator_mapping: dict[tuple[str, ...], type[BaseModel]] = {
                    get_args(model.model_fields[discriminator_value].annotation): model
                    for model in self.model_members
                }

                # Resolve the discriminator field name to its column alias.
                # Pydantic requires all union members to share the same alias for the discriminator field,
                # so the first (or any) union member is sufficient for instantiating AliasMap.
                _model, *_ = self.model_members
                alias_map = AliasMap(model=_model, projection=union_projection)

                return [
                    pl.when(pl.col(alias_map[discriminator_value]).is_in(list(k))).then(
                        pl.struct(union_projection).struct.with_fields(
                            *self.planner._compile_exprs(model=v)
                        )
                    )
                    for k, v in discriminator_mapping.items()
                ]

            case Callable():
                tag_mapping: dict[str, TypeForm] = self._get_tag_mapping()

                discriminator_expression = pl.struct(union_projection).map_elements(
                    function=discriminator_value,
                    return_dtype=pl.String,
                )

                return [
                    pl.when(discriminator_expression == k).then(
                        pl.struct(union_projection).struct.with_fields(
                            *self.planner._compile_exprs(model=v)
                        )
                    )
                    for k, v in tag_mapping.items()
                    # model union members are handled in _compute_model_union_whens
                    if is_pydantic_model_static_type(v)
                ]

            case _:  # pragma: no cover
                assert False, "Expected discriminator to be of type str | Callable."

    def _compute_model_union_whens(self) -> list["pl.When"]:
        return list(
            chain.from_iterable(
                ModelUnionDispatch(
                    type_form=cast(TypeForm, type_form),
                    discriminator=None,
                    planner=self.planner,
                )._compute_whens()
                for type_form in self.model_union_members
            )
        )

    def _resolve_discriminator(self) -> Discriminator:
        if self.discriminator is not None:
            return Discriminator(discriminator=self.discriminator)

        args = (
            get_args(self.type_form) if get_origin(self.type_form) is Annotated else []
        )

        for arg in args:
            match arg:
                case FieldInfo(discriminator=discriminator):
                    assert discriminator is not None, (
                        "Expected discriminator to be non-None."
                    )
                    return (
                        discriminator
                        if isinstance(discriminator, Discriminator)
                        else Discriminator(discriminator=discriminator)
                    )

                case Discriminator():
                    return arg

        raise MissingDiscriminatorError(type_form=self.type_form)

    def _get_tag_mapping(self) -> dict[str, TypeForm]:
        def _generate() -> Iterator[tuple[str, type[BaseModel]]]:
            for type_form in get_args(de_annotate(self.type_form)):
                model, *rest = get_args(type_form)
                tag = next(member for member in rest if isinstance(member, Tag))

                yield tag.tag, model

        return dict(_generate())


class LazyFramePlanner[TModel: type[BaseModel]]:
    def __init__(
        self, model: TModel, data: pl._typing.FrameInitTypes | pl.LazyFrame
    ) -> None:
        self.model = model
        self.lazy_frame: pl.LazyFrame = (
            data if isinstance(data, pl.LazyFrame) else pl.LazyFrame(data=data)
        )

        self.model_registry: MutableMapping[type[BaseModel], ModelInfo] = (
            ModelInfoRegistry(base_cols=self._base_cols)
        )

    def run(self) -> pl.LazyFrame:
        if not self._base_cols:
            return self.lazy_frame

        model_info: ModelInfo = self.model_registry[self.model]
        group_by: str | None = model_info.group_by

        if group_by is None:
            exprs: list[pl.Expr] = self._compile_exprs(model=self.model)
            return self.lazy_frame.select(*exprs) if exprs else self.lazy_frame

        return self.lazy_frame.group_by(group_by, maintain_order=True).agg(
            *self._compile_exprs(model=self.model, group_context=True),
        )

    @cached_property
    def _base_cols(self) -> set[str]:
        return set(self.lazy_frame.collect_schema().names())

    def _compile_exprs(
        self, model: type[BaseModel], group_context: bool = False
    ) -> list[pl.Expr]:
        """Compile Polars expressions according to a model.

        The method runs deduplication logic over the `_generate_exprs` iterator
        and checks for unsatisfiable model definitions on the planner level.

        Expressions are deduplicated by structural equality along pl.Expr.meta;
        fields sharing a binding key (via aliasing) ergo produce a single expression.

        Post-deduplication output name repetition indicates conflicting expressions for a key;
        the model is unsatisfiable then and DuplicateOutputNameError is raised at planning time.

        Note that in group contexts the grouping column is emitted by group_by itself
        and therefore takes part in the output name check.
        """
        meta_exprs_map: dict[ExprMetaNameSpace, pl.Expr] = {
            expr.meta: expr
            for expr in self._generate_exprs(model=model, group_context=group_context)
        }

        def output_names() -> Iterator[str]:
            if group_context and (group_by := self.model_registry[model].group_by):
                yield group_by
            yield from (expr.meta.output_name() for expr in meta_exprs_map.values())

        counts: Counter[str] = Counter(output_names())

        match counts.most_common(n=1):
            case [(output_name, count)] if count > 1:
                raise DuplicateOutputNameError(model=model, output_name=output_name)

        return list(meta_exprs_map.values())

    def _generate_exprs(
        self, model: type[BaseModel], group_context: bool = False
    ) -> Iterator[pl.Expr]:
        model_info: ModelInfo = self.model_registry[model]
        group_by: str | None = model_info.group_by

        for field_name, field_info in model.model_fields.items():
            if get_metadata(field_info=field_info, cls=Opaque) is not None:
                expr = pl.struct(self._base_cols).alias(
                    model_info.unprojected_alias_map[field_name]
                )
                yield (
                    expr.implode().over(group_by)
                    if group_by and not group_context
                    else expr
                )
                continue

            annotation = cast(TypeForm, field_info.annotation)
            aggregation: Aggregation | None = get_metadata(
                field_info=field_info, cls=Aggregation
            )

            if is_pydantic_model_static_type(annotation):
                expr: pl.Expr = self._build_model_struct(annotation).alias(
                    model_info.unprojected_alias_map[field_name]
                )
                reduction: Aggregation = aggregation or Reduce()
                yield expr if not group_context else reduction(expr)

            elif is_pydantic_model_union_static_type(annotation):
                expr: pl.Expr = (
                    ModelUnionDispatch(
                        type_form=cast(
                            TypeForm, get_annotations(model_info.model)[field_name]
                        ),
                        discriminator=field_info.discriminator,
                        planner=self,
                    )
                    .compute_model_expr()
                    .alias(model_info.unprojected_alias_map[field_name])
                )
                reduction: Aggregation = aggregation or Reduce()
                yield expr if not group_context else reduction(expr)

            elif is_parametrized_list_static_type(annotation):
                if model_info.group_by is None:
                    raise MissingGroupByError(model=model_info.model)

                item_annotation: TypeForm
                (item_annotation,) = get_args(annotation)

                if is_pydantic_model_static_type(item_annotation):
                    inner: pl.Expr = self._build_model_struct(item_annotation).alias(
                        model_info.unprojected_alias_map[field_name]
                    )
                elif is_pydantic_model_union_static_type(item_annotation):
                    inner: pl.Expr = (
                        ModelUnionDispatch(
                            type_form=cast(TypeForm, item_annotation),
                            discriminator=field_info.discriminator,
                            planner=self,
                        )
                        .compute_model_expr()
                        .alias(model_info.unprojected_alias_map[field_name])
                    )
                else:
                    dealiased_field_name: str = model_info.alias_map[field_name]
                    if dealiased_field_name not in self._base_cols:
                        continue

                    inner: pl.Expr = pl.col(dealiased_field_name)

                agg: Aggregation = aggregation or Collect()
                expr: pl.Expr = agg(inner)

                yield (
                    expr
                    if group_context
                    else expr.implode().over(partition_by=model_info.group_by)
                )

            else:
                dealiased_field_name: str = model_info.alias_map[field_name]
                if dealiased_field_name not in self._base_cols:
                    continue

                # Skip for top level grouping; group_by auto-assigns grouping column
                if (dealiased_field_name == group_by) and group_context:
                    continue

                if model_info.group_by is None:
                    yield pl.col(dealiased_field_name)
                else:
                    reduction: Aggregation = aggregation or Reduce()
                    expr: pl.Expr = reduction(pl.col(dealiased_field_name))

                    yield (
                        expr
                        if group_context
                        else expr.over(partition_by=model_info.group_by)
                    )

    def _build_model_struct(self, model: type[BaseModel]) -> pl.Expr:
        exprs: list[pl.Expr] = self._compile_exprs(model=model)
        return pl.struct(exprs if exprs else self._base_cols)
