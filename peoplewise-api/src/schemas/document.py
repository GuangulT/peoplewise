from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# As defined in API-Specification for Employee Document Upload
# document_type: "contract" | "certification" | "identification" | "other"
# For schema, a simple string is fine, validation can be done at endpoint or service level.
# Alternatively, use an Enum here as well.


class DocumentBase(BaseModel):
    document_type: str = Field(
        ...,
        description="Type of the document (e.g., contract, certification, id, other)",
    )
    description: Optional[str] = None


class DocumentCreate(
    DocumentBase
):  # Data for creating the DB record, S3 info comes from s3_service
    file_name: str
    file_path: str  # S3 key
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    employee_id: int


class DocumentRead(DocumentBase):
    id: int
    employee_id: int
    file_name: str
    file_size: Optional[int] = None  # In bytes
    mime_type: Optional[str] = None  # e.g., "application/pdf"
    created_at: datetime  # This will come from created_at of the Document model
    download_url: Optional[str] = (
        None  # To be generated on the fly by the service/endpoint
    )

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": 23,
                    "employee_id": 1,
                    "document_type": "contract",
                    "description": "Employment Contract 2024",
                    "file_name": "Employment_Contract_2024.pdf",
                    "file_size": 245632,  # bytes
                    "mime_type": "application/pdf",
                    "created_at": "2024-01-15T10:00:00Z",
                    "download_url": "https://s3.amazonaws.com/bucket/path/to/document_presigned_url_placeholder",
                }
            ]
        },
    }
