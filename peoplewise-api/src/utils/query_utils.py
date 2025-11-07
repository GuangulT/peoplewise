from fastapi import Query
from sqlalchemy.orm import DeclarativeMeta as SQLAlchemyBaseModel, class_mapper
from sqlalchemy.sql.expression import ColumnElement
from typing import Optional, List, Type, Set, Union


class FieldSelectionParams:
    def __init__(self, selected_fields: Optional[Set[str]] = None):
        self.selected_fields = selected_fields

    def get_sqlalchemy_selectable_fields(
        self, model: Type[SQLAlchemyBaseModel]
    ) -> List[Union[ColumnElement, Any]]:  # Any for relationships/hybrid_properties
        """
        Returns a list of SQLAlchemy column objects or model attributes
        corresponding to the selected fields.
        If no fields are selected, or if '*' is in selected_fields, returns the model itself (select all).
        """
        if not self.selected_fields or "*" in self.selected_fields:
            return [model]  # Select all columns of the model

        selectable_fields = []
        mapper = class_mapper(model)

        for field_name in self.selected_fields:
            if field_name in mapper.columns:
                selectable_fields.append(mapper.columns[field_name])
            elif hasattr(model, field_name):
                # This could be a relationship, hybrid_property, or association_proxy.
                # For simple column selection, we might only want to allow mapper.columns.
                # For more advanced cases, this might need more logic to determine
                # if it's a valid selectable attribute (e.g. for relationships,
                # you'd typically load them via options like selectinload, not by listing them here).
                # For now, let's assume if it's an attribute, it's selectable,
                # but be cautious with relationships.
                # A common use case is to select specific columns, not entire related objects via this.
                # If selecting related objects, relationship loading options are preferred.

                # For this basic version, we'll only allow direct column properties.
                # If you want to allow hybrid_properties or other constructs, more checks are needed.
                # For now, we are strict: only columns explicitly in mapper.columns.
                # To allow other attributes, you might do:
                # attribute = getattr(model, field_name)
                # if isinstance(attribute, (ColumnProperty, HybridProperty)): # etc.
                # selectable_fields.append(attribute)
                pass  # Silently ignore non-column fields for this basic version
            else:
                # Field does not exist on the model, skip or raise error
                # raise HTTPException(status_code=400, detail=f"Invalid field for selection: {field_name}")
                pass

        # If after filtering, no valid fields were selected but fields were requested,
        # it's safer to default to selecting the model (all fields) or raise an error.
        # Or, if you want to be strict, return only the valid ones found.
        # If selectable_fields is empty AND self.selected_fields was not empty,
        # it means none of the requested fields were valid direct columns.
        if not selectable_fields and self.selected_fields:
            # This means requested fields were not found or not allowed.
            # Defaulting to all fields might be confusing if specific fields were asked for.
            # Option 1: Return all fields (current behavior if list is empty)
            # return [model]
            # Option 2: Raise an error
            # raise HTTPException(status_code=400, detail="No valid fields selected.")
            # Option 3: Return only valid fields (if any were found and then removed, this path isn't hit)
            # For now, if specific fields were requested but none are valid column names,
            # this will result in an empty list, leading to sqlalchemy selecting all columns if used as `select(*[])`
            # which is not what we want. So, if selectable_fields is empty but fields were requested,
            # it's better to default to the model or raise an error.
            # Let's default to model to avoid empty select lists.
            return [model]

        return selectable_fields if selectable_fields else [model]


def get_field_selection_params(
    fields: Optional[str] = Query(
        None,
        description="Comma-separated list of fields to return (e.g., `id,name,email`). "
        "Use `*` for all fields. If omitted, defaults to all fields.",
        example="id,name,custom_field",
    )
) -> FieldSelectionParams:
    """
    Parses a comma-separated string of field names into a set of unique field names.
    """
    if not fields:
        return FieldSelectionParams(None)  # No specific fields selected, default to all

    selected_field_set = {field.strip() for field in fields.split(",") if field.strip()}

    if not selected_field_set:  # e.g. if fields was just "," or empty strings
        return FieldSelectionParams(None)

    return FieldSelectionParams(selected_field_set)


# Example Usage in an endpoint:
# from fastapi import Depends
# from sqlalchemy.future import select
# from .query_utils import get_field_selection_params, FieldSelectionParams
# from your_models import YourModel # SQLAlchemy model
#
# @router.get("/items")
# async def list_items(
#     db: AsyncSession = Depends(get_db),
#     field_params: FieldSelectionParams = Depends(get_field_selection_params),
# ):
#     selectable_entities = field_params.get_sqlalchemy_selectable_fields(YourModel)
#     stmt = select(*selectable_entities) # Unpack the list of columns/model
#
#     # If selectable_entities was just [YourModel], this becomes select(YourModel)
#     # If it was [YourModel.id, YourModel.name], it becomes select(YourModel.id, YourModel.name)
#
#     # ... add filters, sorting, pagination ...
#     results = await db.execute(stmt)
#     # Process results - if specific columns were selected, results will be Rows of tuples.
#     # If the whole model was selected, results will be Rows of model instances.
#     # You'll need to adapt how you serialize the response based on what was selected.
#     # For example, if specific columns: [row._asdict() for row in results.all()]
#     # If model instances: [YourPydanticSchema.from_orm(row[0]) for row in results.all()]
#     items = results.scalars().all() # A common way if selecting full model instances
#     return items
#
# Note: This utility is basic. For production, consider:
# 1.  Validating field names against a list of allowed fields per model.
# 2.  Handling nested field selection (e.g., `user.address.city`) if using GraphQL-like selection,
#     which would typically involve custom response serialization or more complex query construction
#     (e.g., joining and selecting specific columns from related tables).
# 3.  Integration with Pydantic response models: if you select specific fields, your response model
#     should ideally reflect that, or you need a way to dynamically construct the response.
#     FastAPI's `response_model_exclude_unset` or dynamic Pydantic model creation could be options.
#     Alternatively, always return the full Pydantic model and let client ignore extra fields,
#     but selecting fewer fields at DB level is for performance.
