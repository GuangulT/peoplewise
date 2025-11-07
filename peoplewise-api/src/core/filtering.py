from fastapi import Request
from sqlalchemy import Column, and_
from sqlalchemy.sql.elements import BinaryExpression
from sqlalchemy.orm import DeclarativeMeta as SQLAlchemyBaseModel
from typing import List, Dict, Any, Type, Optional, Callable, Tuple


# Define common filter operations
class FilterOperator:
    EQ = "eq"
    NEQ = "neq"
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    IN = "in"
    NOT_IN = "not_in"
    CONTAINS = "contains"  # For strings
    STARTS_WITH = "startswith"
    ENDS_WITH = "endswith"
    IS_NULL = "isnull"
    IS_NOT_NULL = "isnotnull"


# Mapping from query param operator to SQLAlchemy method/logic
# This is a simplified example. A real implementation might need more robust parsing for types.
OPERATOR_MAP: Dict[str, Callable[[Column, Any], BinaryExpression]] = {
    FilterOperator.EQ: lambda col, val: col == val,
    FilterOperator.NEQ: lambda col, val: col != val,
    FilterOperator.GT: lambda col, val: col > val,
    FilterOperator.GTE: lambda col, val: col >= val,
    FilterOperator.LT: lambda col, val: col < val,
    FilterOperator.LTE: lambda col, val: col <= val,
    FilterOperator.IN: lambda col, val: col.in_(
        val.split(",") if isinstance(val, str) else val
    ),  # Basic split for comma-separated strings
    FilterOperator.NOT_IN: lambda col, val: col.notin_(
        val.split(",") if isinstance(val, str) else val
    ),
    FilterOperator.CONTAINS: lambda col, val: (
        col.contains(val, autoescape=True) if isinstance(val, str) else False
    ),  # autoescape for LIKE
    FilterOperator.STARTS_WITH: lambda col, val: (
        col.startswith(val, autoescape=True) if isinstance(val, str) else False
    ),
    FilterOperator.ENDS_WITH: lambda col, val: (
        col.endswith(val, autoescape=True) if isinstance(val, str) else False
    ),
    FilterOperator.IS_NULL: lambda col, val: (
        col.is_(None) if str(val).lower() == "true" else col.isnot(None)
    ),  # val is 'true' or 'false'
    FilterOperator.IS_NOT_NULL: lambda col, val: (
        col.isnot(None) if str(val).lower() == "true" else col.is_(None)
    ),
}


class ModelFilterSet:
    def __init__(self, model: Type[SQLAlchemyBaseModel], request: Request):
        self.model = model
        self.request = request
        self.query_params = request.query_params

    def _parse_filter_param(
        self, param_name: str, param_value: str
    ) -> Optional[Tuple[str, str, Any]]:
        """
        Parses a filter parameter like "field__operator" into (field, operator, value).
        Example: "age__gte=30" -> ("age", "gte", "30")
                 "name=John" -> ("name", "eq", "John") (default operator)
        """
        parts = param_name.split("__")
        field_name = parts[0]

        operator_suffix = FilterOperator.EQ  # Default operator
        if len(parts) > 1 and parts[1] in OPERATOR_MAP:
            operator_suffix = parts[1]

        # TODO: Type conversion for param_value based on model field type
        # For now, it's passed as a string or basic type.
        # A more advanced system would inspect the model's column type (int, bool, date)
        # and try to convert param_value accordingly before applying the operator.
        # E.g., if model.age is Integer, convert "30" to 30.

        return field_name, operator_suffix, param_value

    def get_sqlalchemy_filter_conditions(self) -> List[BinaryExpression]:
        filter_clauses: List[BinaryExpression] = []

        for param_name, param_value in self.query_params.items():
            # Avoid processing pagination, sort, fields parameters as filters
            if param_name in ["page", "limit", "sort", "fields"]:
                continue

            parsed = self._parse_filter_param(param_name, param_value)
            if not parsed:
                continue

            field_name, operator_str, value = parsed

            if not hasattr(self.model, field_name):
                # Invalid field for this model, skip or raise error
                # raise HTTPException(status_code=400, detail=f"Invalid filter field: {field_name}")
                continue

            column: Column = getattr(self.model, field_name)
            operator_func = OPERATOR_MAP.get(operator_str)

            if operator_func:
                try:
                    # TODO: Add type casting here based on column.type
                    # e.g. if column.type is Integer, int(value)
                    # if column.type is Boolean, value.lower() in ('true', '1', 'yes')
                    # This part is crucial for correct filtering.
                    # For now, we pass value as is, which might work for strings or if DB handles cast.

                    # Specific handling for IS_NULL / IS_NOT_NULL where value is 'true'/'false'
                    if operator_str in [
                        FilterOperator.IS_NULL,
                        FilterOperator.IS_NOT_NULL,
                    ]:
                        processed_value = str(value).lower() == "true"
                        filter_clauses.append(operator_func(column, processed_value))
                    elif (
                        operator_str == FilterOperator.IN
                        or operator_str == FilterOperator.NOT_IN
                    ):
                        # Assuming comma-separated values for IN/NOT_IN if it's a string
                        if isinstance(value, str):
                            list_values = [v.strip() for v in value.split(",")]
                            # TODO: Further type conversion for each item in list_values
                            filter_clauses.append(operator_func(column, list_values))
                        else:  # if already a list (e.g. from repeated query params)
                            filter_clauses.append(operator_func(column, value))

                    else:  # For other operators
                        filter_clauses.append(operator_func(column, value))
                except Exception:
                    # Error during value conversion or operator application, skip or log
                    # e.g. logger.warning(f"Could not apply filter for {param_name}={param_value}")
                    continue

        return filter_clauses if not filter_clauses else [and_(*filter_clauses)]


async def get_filter_params(
    request: Request, model: Type[SQLAlchemyBaseModel]
) -> ModelFilterSet:
    """
    Factory dependency to create a ModelFilterSet for a specific model.
    This isn't a direct dependency to be used in path operations like `Depends(get_filter_params)`.
    Instead, you'd create a specific dependency for each model in your endpoint file:

    async def get_employee_filters(request: Request):
        return ModelFilterSet(model=Employee, request=request)

    Then in your endpoint:
    list_employees(filters: ModelFilterSet = Depends(get_employee_filters))
    """
    return ModelFilterSet(model=model, request=request)


# How to use in an endpoint:
#
# 1. Create a specific filter dependency for your model in your endpoints file:
#    from src.core.filtering import ModelFilterSet
#    from src.models.employee import Employee # Your SQLAlchemy model
#
#    async def get_employee_filters(request: Request) -> ModelFilterSet:
#        return ModelFilterSet(model=Employee, request=request)
#
# 2. Use it in your endpoint:
#    from fastapi import Depends
#    from sqlalchemy.future import select
#
#    @router.get("/employees")
#    async def list_employees(
#        db: AsyncSession = Depends(get_db),
#        filters: ModelFilterSet = Depends(get_employee_filters),
#    ):
#        stmt = select(Employee)
#        filter_conditions = filters.get_sqlalchemy_filter_conditions()
#        if filter_conditions:
#            stmt = stmt.where(*filter_conditions) # Use * to unpack the list if `and_` is used
#        # ... execute query ...

# This is a basic structure. Enhancements:
# - Automatic type conversion based on model column types.
# - Support for relationship filtering (e.g., user__role__name="admin").
# - Whitelisting/blacklisting filterable fields per model.
# - More sophisticated parsing of query parameter values (e.g., for dates, booleans).
# - Using a dedicated QueryParams dependency that has already parsed and validated types.
