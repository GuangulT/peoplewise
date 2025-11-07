from fastapi import UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List, Optional, Tuple, Dict, Any
from datetime import datetime, timezone  # Ensure timezone for datetime objects

from src.models.document import Document
from src.models.employee import Employee  # For employee existence check
from src.schemas.document import DocumentCreate, DocumentRead  # Pydantic schemas
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams
from src.services.s3_service import S3Service

# Placeholder for actual database operations.


class DocumentService:
    async def upload_document(
        self,
        db: AsyncSession,
        s3_service: S3Service,
        employee_id: int,
        file: UploadFile,
        document_type: str,
        description: Optional[str],
    ) -> Optional[Document]:

        # 1. Check if employee exists (optional, depends on if FK constraint handles it)
        # In a real app, you'd query:
        # employee_check = await db.get(Employee, employee_id)
        # if not employee_check:
        #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee with id {employee_id} not found.")

        # 2. Upload file to S3 (mocked)
        s3_file_info = await s3_service.upload_file(
            file_obj=file, employee_id=employee_id, document_type=document_type
        )
        if not s3_file_info:  # Should not happen with current mock, but good check
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload file to S3.",
            )

        # 3. Create Document DB record
        document_data_for_db = DocumentCreate(
            employee_id=employee_id,
            document_type=document_type,
            description=description,
            file_name=s3_file_info["file_name"],
            file_path=s3_file_info["file_path"],  # S3 Key
            file_size=s3_file_info["file_size"],
            mime_type=s3_file_info["mime_type"],
        )

        # Mock DB operation
        print(
            f"[MOCK DB] Creating document record: {document_data_for_db.model_dump()}"
        )
        # db_document = Document(**document_data_for_db.model_dump())
        # db.add(db_document)
        # await db.commit()
        # await db.refresh(db_document)

        # Return a mock Document object
        mock_db_document = Document(
            id=123,  # Placeholder ID
            **document_data_for_db.model_dump(),
            created_at=datetime.now(timezone.utc),  # from TimestampMixin
            updated_at=datetime.now(timezone.utc),  # from TimestampMixin
        )
        return mock_db_document

    async def get_document_by_id(
        self, db: AsyncSession, document_id: int, s3_service: S3Service
    ) -> Optional[DocumentRead]:
        # Mock DB operation
        print(f"[MOCK DB] Getting document by ID: {document_id}")
        if document_id == 123:  # Assuming this ID was 'created' by upload_document mock
            mock_doc_model = Document(
                id=123,
                employee_id=1,
                document_type="contract",
                file_name="mock_contract.pdf",
                file_path="employees/1/documents/contract/mock_key.pdf",
                file_size=10240,
                mime_type="application/pdf",
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            # Generate download URL (mocked)
            download_url = s3_service.generate_presigned_url(mock_doc_model.file_path)

            doc_read = DocumentRead.model_validate(mock_doc_model)
            doc_read.download_url = download_url
            return doc_read
        return None

    async def list_documents_for_employee(
        self,
        db: AsyncSession,
        employee_id: int,
        pagination: PaginationParams,
        s3_service: S3Service,  # To generate download URLs
    ) -> Tuple[List[DocumentRead], PaginationInfo]:
        # Mock DB operation
        print(
            f"[MOCK DB] Listing documents for employee ID: {employee_id}. Page: {pagination.page}, Limit: {pagination.limit}"
        )

        # employee_check = await db.get(Employee, employee_id)
        # if not employee_check:
        #     # Or return empty list and proper pagination if preferred over 404
        #     raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee with id {employee_id} not found.")

        items_read: List[DocumentRead] = []
        total_items = 0

        if employee_id == 1:  # Only return docs if it's for our known mock employee
            mock_doc_model = Document(
                id=123,
                employee_id=1,
                document_type="contract",
                file_name="mock_contract.pdf",
                file_path="employees/1/documents/contract/mock_key.pdf",
                file_size=10240,
                mime_type="application/pdf",
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            doc_read = DocumentRead.model_validate(mock_doc_model)
            doc_read.download_url = s3_service.generate_presigned_url(
                mock_doc_model.file_path
            )
            items_read = [doc_read]
            total_items = 1

        # Pagination logic (from employee_service.py helper for consistency)
        total_pages = (total_items + pagination.limit - 1) // pagination.limit
        if total_pages == 0 and total_items == 0:
            total_pages = 1

        pagination_info = PaginationInfo(
            page=pagination.page,
            limit=pagination.limit,
            total_items=total_items,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1 and total_pages > 0,
        )
        return items_read, pagination_info

    async def delete_document(
        self, db: AsyncSession, s3_service: S3Service, document_id: int
    ) -> bool:
        # Mock DB operation
        print(f"[MOCK DB] Getting document for deletion: {document_id}")
        # db_document = await db.get(Document, document_id) # Fetch first
        # if not db_document:
        #     return False # Or raise 404

        # For mock, assume document 123 exists
        if document_id != 123:
            return False

        mock_s3_key = "employees/1/documents/contract/mock_key.pdf"  # Key of doc 123

        # 1. Delete from S3 (mocked)
        s3_deleted = s3_service.delete_file(s3_key=mock_s3_key)
        if not s3_deleted:
            # Log error, potentially don't delete from DB or handle inconsistency
            print(
                f"[MOCK ERROR] Failed to delete document from S3: s3_key={mock_s3_key}"
            )
            # Depending on policy, you might still delete the DB record or mark as orphaned.
            # For now, if S3 delete fails, we say the overall delete failed.
            return False

        # 2. Delete from DB (mocked)
        print(f"[MOCK DB] Deleting document record ID: {document_id}")
        # await db.delete(db_document)
        # await db.commit()
        return True

    async def list_all_documents(
        self,
        db: AsyncSession,
        pagination: PaginationParams,
        s3_service: S3Service,  # To generate download URLs
    ) -> Tuple[List[DocumentRead], PaginationInfo]:
        # Mock DB operation
        print(
            f"[MOCK DB] Listing all documents. Page: {pagination.page}, Limit: {pagination.limit}"
        )

        # In a real implementation, you would query all documents:
        # query = select(Document).order_by(Document.created_at.desc())
        # offset = (pagination.page - 1) * pagination.limit
        # documents = await db.execute(query.offset(offset).limit(pagination.limit))
        # db_documents = documents.scalars().all()

        items_read: List[DocumentRead] = []
        total_items = 0

        # Return mock document data
        mock_doc_model = Document(
            id=123,
            employee_id=1,
            document_type="contract",
            file_name="mock_contract.pdf",
            file_path="employees/1/documents/contract/mock_key.pdf",
            file_size=10240,
            mime_type="application/pdf",
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        doc_read = DocumentRead.model_validate(mock_doc_model)
        doc_read.download_url = s3_service.generate_presigned_url(
            mock_doc_model.file_path
        )
        items_read = [doc_read]
        total_items = 1

        # Pagination logic
        total_pages = (total_items + pagination.limit - 1) // pagination.limit
        if total_pages == 0 and total_items == 0:
            total_pages = 1

        pagination_info = PaginationInfo(
            page=pagination.page,
            limit=pagination.limit,
            total_items=total_items,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1 and total_pages > 0,
        )
        return items_read, pagination_info


# Dependency for DocumentService
def get_document_service() -> DocumentService:
    return DocumentService()
