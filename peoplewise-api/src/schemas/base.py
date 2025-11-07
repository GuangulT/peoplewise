from pydantic import BaseModel
from typing import Optional, Any, List, Dict, TypeVar, Generic

T = TypeVar("T")


class BaseResponse(BaseModel):
    success: bool
    message: Optional[str] = None


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[List[Dict[str, Any]]] = None


class ErrorResponse(BaseResponse):
    success: bool = False
    error: ErrorDetail


class SuccessResponse(BaseResponse, Generic[T]):
    success: bool = True
    data: Optional[T] = None
    
    @classmethod
    def __class_getitem__(cls, item):
        """
        Override to handle schema rebuilding for generic types.
        This ensures forward references are resolved when creating parameterized generics.
        """
        # Get the parameterized class
        parameterized_class = super().__class_getitem__(item)
        
        # Try to rebuild the model to resolve forward references
        try:
            if hasattr(item, 'model_rebuild'):
                item.model_rebuild()
            parameterized_class.model_rebuild()
        except Exception:
            # If rebuild fails, it will be handled later
            pass
            
        return parameterized_class


ErrorResponse.model_config = {
    "json_schema_extra": {
        "examples": [
            {
                "success": False,
                "error": {
                    "code": "NOT_FOUND",
                    "message": "Resource not found.",
                    "details": [
                        {"path": ["id"], "message": "User with id 100 not found."}
                    ],
                },
            }
        ]
    }
}

SuccessResponse.model_config = {
    "json_schema_extra": {
        "examples": [
            {"success": True, "data": {"id": 1, "name": "Example Item"}},
            {"success": True, "message": "Operation completed successfully."},
        ]
    }
}
