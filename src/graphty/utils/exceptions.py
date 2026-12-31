from pydantic import BaseModel
from typing_extensions import TypeForm


class MissingGroupByError(Exception):
    def __init__(self, model: type[BaseModel]) -> None:
        self.model = model

        super().__init__(model)

    def __str__(self) -> str:
        return (
            f"Model '{self.model.__name__}' with aggregation target "
            "does not specify ConfigDict.group_by."
        )


class InvalidGroupByError(Exception):
    def __init__(self, model: type[BaseModel], group_by_value: str) -> None:
        self.model = model
        self.group_by_value = group_by_value

        super().__init__(model, group_by_value)

    def __str__(self) -> str:
        return (
            f"Invalid grouping key '{self.group_by_value}' "
            f"for '{self.model.__name__}'. "
            "Grouping keys must reference scalar model fields."
        )


class GroupByColumnNotFoundError(Exception):
    def __init__(
        self,
        model: type[BaseModel],
        group_by_value: str,
        group_by_column: str,
        projection: set[str],
    ) -> None:
        self.model = model
        self.group_by_value = group_by_value
        self.group_by_column = group_by_column
        self.projection = projection

        super().__init__(model, group_by_value, group_by_column, projection)

    def __str__(self) -> str:
        return (
            f"Grouping key '{self.group_by_value}' for '{self.model.__name__}' "
            "does not reference a column in the data projection. "
            f"Expected column '{self.group_by_column}' (alias-resolved); "
            f"available columns: {sorted(self.projection)}."
        )


class MissingDiscriminatorError(Exception):
    def __init__(self, type_form: TypeForm) -> None:
        self.type_form = type_form

        super().__init__(type_form)

    def __str__(self) -> str:
        return (
            "Multi-Model unions must be discriminated unions. "
            f"Unable to extract discriminator for union type '{self.type_form}'."
        )


class DuplicateOutputNameError(Exception):
    def __init__(self, model: type[BaseModel], output_name: str) -> None:
        self.model = model
        self.output_name = output_name

        super().__init__(model, output_name)

    def __str__(self) -> str:
        return (
            "Planner computed conflicting expressions for output name "
            f"'{self.output_name}' in model '{self.model.__name__}'. "
            "The model is ambiguous: several fields resolve to the same key "
            "but require different values, so no binding can satisfy these "
            "field definitions."
        )
