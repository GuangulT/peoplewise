from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
    File,
    UploadFile,
    Form,
    Path,
)
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.db.database import get_db
from src.schemas.document import DocumentRead
from src.schemas.base import SuccessResponse
from src.schemas.common import PaginatedResponse, PaginatedResponseData, PaginationInfo
from src.services.document_service import DocumentService, get_document_service
from src.services.s3_service import S3Service, get_s3_service
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser  # For type hinting current_user
from src.core.pagination import PaginationParams, get_pagination_params

# Using two routers: one for employee-nested operations, one for direct document operations
employee_docs_router = APIRouter()  # For /employees/{employee_id}/documents
documents_router = APIRouter()  # For /documents/{document_id}


@employee_docs_router.post(
    "/{employee_id}/documents",
    response_model=SuccessResponse[DocumentRead],
    status_code=status.HTTP_201_CREATED,
    summary="Upload Employee Document",
    description="Uploads a document for a specific employee.",
)
async def upload_employee_document_endpoint(
    employee_id: int = Path(
        ..., title="The ID of the employee to associate the document with"
    ),
    file: UploadFile = File(..., description="The document file to upload."),
    document_type: str = Form(
        ..., description="Type of the document (e.g., contract, certification)."
    ),
    description: Optional[str] = Form(
        None, description="Optional description for the document."
    ),
    db: AsyncSession = Depends(get_db),
    s3_service: S3Service = Depends(get_s3_service),
    doc_service: DocumentService = Depends(get_document_service),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Add role-based authorization if needed, e.g., only HR or manager can upload for employee.
    # Consider checking if current_user is the employee themselves or has rights over employee_id.

    if file.size is None or file.size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty or size cannot be determined.",
        )
    if file.filename is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="File name cannot be empty."
        )

    db_document = await doc_service.upload_document(
        db=db,
        s3_service=s3_service,
        employee_id=employee_id,
        file=file,
        document_type=document_type,
        description=description,
    )
    if not db_document:  # Should be handled by exceptions in service if critical
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload document.",
        )

    # The DocumentRead schema expects a download_url. The service's mock get_document_by_id adds it.
    # For create, we might want to add it here too if not done by service.
    # For now, assume service.upload_document's returned object is sufficient for DocumentRead.model_validate
    # or that DocumentRead will fetch it if it's a computed field.
    # Let's make the service method return the full DocumentRead object.

    # Re-fetch or construct DocumentRead with URL for the response
    doc_read_response = await doc_service.get_document_by_id(
        db, db_document.id, s3_service
    )
    if not doc_read_response:  # Should not happen if just created
        return SuccessResponse[DocumentRead](
            data=DocumentRead.model_validate(db_document)
        )

    return SuccessResponse[DocumentRead](data=doc_read_response)


@employee_docs_router.get(
    "/{employee_id}/documents",
    response_model=PaginatedResponse[DocumentRead],
    summary="List Employee Documents",
    description="Retrieves a paginated list of documents for a specific employee.",
)
async def list_employee_documents_endpoint(
    employee_id: int = Path(
        ..., title="The ID of the employee whose documents to list"
    ),
    db: AsyncSession = Depends(get_db),
    s3_service: S3Service = Depends(get_s3_service),  # Needed to generate download URLs
    doc_service: DocumentService = Depends(get_document_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Authorization: Is current_user allowed to see documents for employee_id?

    documents_read, pagination_info = await doc_service.list_documents_for_employee(
        db=db, employee_id=employee_id, pagination=pagination, s3_service=s3_service
    )

    paginated_data = PaginatedResponseData(
        items=documents_read, pagination=pagination_info
    )
    return PaginatedResponse[DocumentRead](data=paginated_data)


@documents_router.get(
    "/{document_id}/download-url",
    response_model=SuccessResponse[str],  # Just returning the URL in data field
    summary="Get Document Download URL",
    description="Retrieves a pre-signed download URL for a specific document.",
)
async def get_document_download_url_endpoint(
    document_id: int = Path(..., title="The ID of the document"),
    db: AsyncSession = Depends(get_db),
    s3_service: S3Service = Depends(get_s3_service),
    doc_service: DocumentService = Depends(
        get_document_service
    ),  # To get document info like s3_key
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    doc_read = await doc_service.get_document_by_id(
        db=db, document_id=document_id, s3_service=s3_service
    )
    if not doc_read or not doc_read.download_url:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found or URL unavailable.",
        )

    # TODO: Authorization: Can current_user access this specific document? (e.g., check employee_id on doc)
    return SuccessResponse[str](
        data=doc_read.download_url, message="Download URL successfully generated."
    )


@documents_router.delete(
    "/{document_id}",
    response_model=SuccessResponse[None],
    summary="Delete Document",
    description="Deletes a specific document (from S3 and database).",
)
async def delete_document_endpoint(
    document_id: int = Path(..., title="The ID of the document to delete"),
    db: AsyncSession = Depends(get_db),
    s3_service: S3Service = Depends(get_s3_service),
    doc_service: DocumentService = Depends(get_document_service),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Authorization: Can current_user delete this document?

    success = await doc_service.delete_document(
        db=db, s3_service=s3_service, document_id=document_id
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found or failed to delete.",
        )
    return SuccessResponse[None](message="Document successfully deleted.")


@documents_router.get(
    "/",
    response_model=PaginatedResponse[DocumentRead],
    summary="List All Documents",
    description="Retrieves a paginated list of all documents in the system.",
)
async def list_all_documents_endpoint(
    db: AsyncSession = Depends(get_db),
    s3_service: S3Service = Depends(get_s3_service),
    doc_service: DocumentService = Depends(get_document_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Authorization: Only allow HR/Admin to view all documents

    documents_read, pagination_info = await doc_service.list_all_documents(
        db=db, pagination=pagination, s3_service=s3_service
    )

    paginated_data = PaginatedResponseData(
        items=documents_read, pagination=pagination_info
    )
    return PaginatedResponse[DocumentRead](data=paginated_data)


@documents_router.get(
    "/employee/{employee_id}",
    response_model=PaginatedResponse[DocumentRead],
    summary="List Employee Documents (Alternative Route)",
    description="Retrieves a paginated list of documents for a specific employee (alternative to employee nested route).",
)
async def list_employee_documents_alt_endpoint(
    employee_id: int = Path(..., title="The ID of the employee whose documents to list"),
    db: AsyncSession = Depends(get_db),
    s3_service: S3Service = Depends(get_s3_service),
    doc_service: DocumentService = Depends(get_document_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Authorization: Is current_user allowed to see documents for employee_id?

    documents_read, pagination_info = await doc_service.list_documents_for_employee(
        db=db, employee_id=employee_id, pagination=pagination, s3_service=s3_service
    )

    paginated_data = PaginatedResponseData(
        items=documents_read, pagination=pagination_info
    )
    return PaginatedResponse[DocumentRead](data=paginated_data)
