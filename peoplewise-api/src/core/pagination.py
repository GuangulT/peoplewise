from fastapi import Query
from pydantic import BaseModel
from typing import Dict


class PaginationParams(BaseModel):
    limit: int
    offset: int
    page: int  # Keep original page for constructing PaginationInfo

    model_config = {
        "json_schema_extra": {"examples": [{"limit": 20, "offset": 0, "page": 1}]}
    }


def get_pagination_params(
    page: int = Query(1, ge=1, description="Page number, starting from 1."),
    limit: int = Query(
        20, ge=1, le=100, description="Number of items per page (max 100)."
    ),
) -> PaginationParams:
    """
    Provides pagination parameters (limit and offset) based on page and limit query parameters.
    Offset is calculated as (page - 1) * limit.
    """
    offset = (page - 1) * limit
    return PaginationParams(limit=limit, offset=offset, page=page)


# Example of how to use this to create PaginationInfo for the response:
from src.schemas.common import PaginationInfo


def create_pagination_info(
    total_items: int,
    pagination_params: PaginationParams
) -> PaginationInfo:
    total_pages = (total_items + pagination_params.limit - 1) // pagination_params.limit
    return PaginationInfo(
        page=pagination_params.page,
        limit=pagination_params.limit,
        total_items=total_items,
        total_pages=total_pages,
        has_next=pagination_params.page < total_pages,
        has_prev=pagination_params.page > 1 and total_pages > 0
    )
