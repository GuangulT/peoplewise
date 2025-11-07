import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile
import structlog
from typing import Dict, Optional, Any
import uuid

from src.core.config import settings

logger = structlog.get_logger(__name__)


class S3Service:
    def __init__(self):
        if settings.S3_ENDPOINT_URL and settings.S3_ENDPOINT_URL.strip() != "":
            # For LocalStack/MinIO
            self.s3_client = boto3.client(
                "s3",
                aws_access_key_id=settings.S3_ACCESS_KEY_ID,
                aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
                region_name=settings.S3_REGION,
                endpoint_url=settings.S3_ENDPOINT_URL,
            )
        else:
            # For AWS S3
            self.s3_client = boto3.client(
                "s3",
                aws_access_key_id=settings.S3_ACCESS_KEY_ID,
                aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
                region_name=settings.S3_REGION,
            )
        self.bucket_name = settings.S3_BUCKET_NAME
        logger.info(
            "S3Service initialized",
            bucket_name=self.bucket_name,
            region=settings.S3_REGION,
            endpoint_url=(
                settings.S3_ENDPOINT_URL
                if settings.S3_ENDPOINT_URL
                else "AWS S3 Default"
            ),
        )

    async def upload_file(
        self, file_obj: UploadFile, employee_id: int, document_type: str
    ) -> Dict[str, Any]:
        """
        MOCK: Simulates uploading a file to S3.
        In a real implementation, this would stream file_obj.file to S3.
        Generates a mock S3 key (file_path).
        """
        # Sanitize filename or generate a new one to avoid issues
        original_filename = file_obj.filename if file_obj.filename else "unknown_file"
        safe_filename = "".join(
            c if c.isalnum() or c in [".", "_", "-"] else "_" for c in original_filename
        )

        # Create a unique path/key for S3, e.g., employees/{employee_id}/documents/{document_type}/{uuid}_{filename}
        s3_key = f"employees/{employee_id}/documents/{document_type}/{str(uuid.uuid4())}_{safe_filename}"

        logger.info(
            "[MOCK] S3 Upload",
            bucket=self.bucket_name,
            s3_key=s3_key,
            original_filename=original_filename,
            content_type=file_obj.content_type,
            file_size=file_obj.size,  # Requires a SpooledTemporaryFile that has been spooled or actual file
        )

        # In a real scenario:
        # try:
        #     self.s3_client.upload_fileobj(
        #         file_obj.file, # The actual file-like object
        #         self.bucket_name,
        #         s3_key,
        #         ExtraArgs={"ContentType": file_obj.content_type}
        #     )
        # except ClientError as e:
        #     logger.error("S3 Upload Failed", error=e, s3_key=s3_key)
        #     raise HTTPException(status_code=500, detail="Could not upload file to S3.")
        # finally:
        #     await file_obj.close() # Ensure file is closed

        await file_obj.close()  # Important to close the UploadFile

        return {
            "file_path": s3_key,  # This is the S3 key
            "file_name": original_filename,  # Or safe_filename if preferred for DB record
            "mime_type": file_obj.content_type,
            "file_size": file_obj.size,
        }

    def generate_presigned_url(
        self, s3_key: str, expiration: int = 3600
    ) -> Optional[str]:
        """
        MOCK: Simulates generating an S3 pre-signed URL for downloading.
        """
        logger.info(
            "[MOCK] S3 Generate Presigned URL", bucket=self.bucket_name, s3_key=s3_key
        )
        # In a real scenario:
        # try:
        #     url = self.s3_client.generate_presigned_url(
        #         'get_object',
        #         Params={'Bucket': self.bucket_name, 'Key': s3_key},
        #         ExpiresIn=expiration
        #     )
        #     return url
        # except ClientError as e:
        #     logger.error("S3 Presigned URL Generation Failed", error=e, s3_key=s3_key)
        #     return None

        # Return a dummy URL for mock
        return f"https://{self.bucket_name}.s3.{settings.S3_REGION}.amazonaws.com/{s3_key}?presigned_mock_params=xyz"

    def delete_file(self, s3_key: str) -> bool:
        """
        MOCK: Simulates deleting a file from S3.
        """
        logger.info("[MOCK] S3 Delete File", bucket=self.bucket_name, s3_key=s3_key)
        # In a real scenario:
        # try:
        #     self.s3_client.delete_object(Bucket=self.bucket_name, Key=s3_key)
        #     return True
        # except ClientError as e:
        #     logger.error("S3 Delete Failed", error=e, s3_key=s3_key)
        #     return False
        return True


# Dependency for S3Service
def get_s3_service() -> S3Service:
    # This could be enhanced with caching if S3Service initialization is expensive,
    # but for boto3 client, it's generally lightweight.
    return S3Service()
