from collections import UserDict
from functools import cached_property

from pydantic import BaseModel

from graphty.utils.alias_map import AliasMap
from graphty.utils.exceptions import (
    GroupByColumnNotFoundError,
    InvalidCompositeGroupByError,
    InvalidGroupByError,
)
from graphty.utils.type_utils import is_structured_field_static_type


class ModelInfo[TModel: type[BaseModel]]:
    def __init__(self, model: TModel, base_cols: set[str]) -> None:
        self.model = model
        self.base_cols = base_cols

    @cached_property
    def alias_map(self) -> AliasMap:
        return AliasMap(model=self.model, projection=self.base_cols)

    @cached_property
    def model_projection(self) -> set[str]:
        return {
            self.alias_map[field_name]
            for field_name, field_info in self.model.model_fields.items()
            if not is_structured_field_static_type(field_info.annotation)
        }

    @cached_property
    def group_by(self) -> tuple[str, ...] | None:
        """Alias-resolved grouping columns of the model, or None if ungrouped.

        A single grouping key is normalized to a 1-tuple; a sequence of keys
        denotes a composite key, i.e. instance identity is the tuple of all key values.
        """
        group_by_values: tuple[str, ...]

        match self.model.model_config.get("group_by"):
            case None:
                return None
            case str() as group_by_value:
                group_by_values = (group_by_value,)
            case [*group_by_value]:
                group_by_values = tuple(group_by_value)
            case group_by_value:
                msg = (
                    "Expected ConfigDict.group_by to be a str or a sequence of str "
                    f"for '{self.model.__name__}'. Got '{group_by_value!r}'."
                )
                raise TypeError(msg)

        if not group_by_values:
            raise InvalidCompositeGroupByError(
                model=self.model, group_by_value=(), group_by_columns=()
            )

        applicable_fields: set[str] = {
            field_name
            for field_name, field_info in self.model.model_fields.items()
            if not is_structured_field_static_type(field_info.annotation)
        }

        if (
            invalid_value := next(
                (value for value in group_by_values if value not in applicable_fields),
                None,
            )
        ) is not None:
            raise InvalidGroupByError(group_by_value=invalid_value, model=self.model)

        group_by_columns: tuple[str, ...] = tuple(
            self.alias_map[value] for value in group_by_values
        )

        # Duplicate key fields, or distinct key fields aliased to the same column,
        # indicate a modelling error rather than a meaningful composite key.
        if len(set(group_by_columns)) != len(group_by_columns):
            raise InvalidCompositeGroupByError(
                model=self.model,
                group_by_value=group_by_values,
                group_by_columns=group_by_columns,
            )

        # Unlike absent value columns, absent grouping columns cannot be forwarded to Pydantic;
        # also, a default value on a grouping key field cannot meaningfully partition rows.
        if (
            missing := next(
                (
                    (value, column)
                    for value, column in zip(
                        group_by_values, group_by_columns, strict=True
                    )
                    if column not in self.base_cols
                ),
                None,
            )
        ) is not None:
            missing_value, missing_column = missing
            raise GroupByColumnNotFoundError(
                model=self.model,
                group_by_value=missing_value,
                group_by_column=missing_column,
                projection=self.base_cols,
            )

        return group_by_columns


class ModelInfoRegistry(UserDict[type[BaseModel], ModelInfo]):
    def __init__(self, base_cols: set[str]) -> None:
        self.base_cols = base_cols
        self.data: dict[type[BaseModel], ModelInfo] = {}

    def __missing__(self, key: type[BaseModel]) -> ModelInfo:
        self.data[key] = ModelInfo(model=key, base_cols=self.base_cols)
        return self[key]
