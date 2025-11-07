from fastapi import Query
from sqlalchemy import asc, desc, Column
from typing import Optional, List, Tuple, Type, Any
from sqlalchemy.orm import (
    DeclarativeMeta as SQLAlchemyBaseModel,
)  # Or your specific Base
from sqlalchemy.sql.elements import UnaryExpression


class SortDirection(str):
    ASC = "asc"
    DESC = "desc"

    @classmethod
    def _missing_(cls, value):
        if value.lower() == "asc":
            return cls.ASC
        if value.lower() == "desc":
            return cls.DESC
        return None


class SortingParams:
    def __init__(self, sort_fields: Optional[List[Tuple[str, SortDirection]]]):
        self.sort_fields = sort_fields if sort_fields else []

    def get_sqlalchemy_order_by(
        self, model: Type[SQLAlchemyBaseModel]
    ) -> List[UnaryExpression]:
        order_by_clauses = []
        if not self.sort_fields:
            return []  # No sorting specified

        for field_name, direction in self.sort_fields:
            if not hasattr(model, field_name):
                # Handle invalid field name - skip, raise error, or log
                # For now, we'll skip invalid fields to be more robust
                # In a real app, you might want to raise HTTPException(400, "Invalid sort field")
                continue

            column: Column = getattr(model, field_name)
            if direction == SortDirection.DESC:
                order_by_clauses.append(desc(column))
            else:  # Default to ASC
                order_by_clauses.append(asc(column))

        return order_by_clauses


def get_sorting_params(
    sort: Optional[str] = Query(
        None,
        description="Sort fields. Format: `field1:asc,field2:desc`. "
        "Valid directions: `asc`, `desc`.",
        example="name:asc,created_at:desc",
    )
) -> SortingParams:
    """
    Parses a sort query parameter string (e.g., "name:asc,age:desc")
    into a list of tuples like [('name', 'asc'), ('age', 'desc')].
    Validates sort directions.
    """
    if not sort:
        return SortingParams(None)

    parsed_sorts: List[Tuple[str, SortDirection]] = []
    sort_pairs = sort.split(",")
    for pair in sort_pairs:
        parts = pair.split(":")
        field = parts[0].strip()
        direction_str = parts[1].strip().lower() if len(parts) > 1 else "asc"

        direction = SortDirection._missing_(direction_str)
        if not direction:
            # Handle invalid direction - skip, default to asc, or raise error
            # For now, default to ASC for unrecognized directions after trying common ones
            direction = SortDirection.ASC
            # Or raise HTTPException(400, f"Invalid sort direction: {direction_str}")

        if field:  # Ensure field is not empty
            parsed_sorts.append((field, direction))

    return SortingParams(parsed_sorts)


# Example Usage in an endpoint:
# from fastapi import Depends
# from sqlalchemy.future import select
# from .sorting import get_sorting_params, SortingParams
# from your_models import YourModel # SQLAlchemy model
#
# @router.get("/items")
# async def list_items(
#     db: AsyncSession = Depends(get_db),
#     sorting: SortingParams = Depends(get_sorting_params),
# ):
#     stmt = select(YourModel)
#     order_by_clauses = sorting.get_sqlalchemy_order_by(YourModel)
#     if order_by_clauses:
#         stmt = stmt.order_by(*order_by_clauses)
#     # ... execute query ...
