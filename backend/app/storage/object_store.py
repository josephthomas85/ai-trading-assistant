from dataclasses import dataclass

import boto3

from app.core.config import Settings


@dataclass(frozen=True)
class ObjectRef:
    bucket: str
    key: str


class ObjectStorage:
    """S3-compatible boundary for raw datasets, model artifacts, and large exports."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = boto3.client(
            "s3",
            endpoint_url=settings.object_storage_endpoint_url,
            aws_access_key_id=settings.object_storage_access_key_id,
            aws_secret_access_key=settings.object_storage_secret_access_key,
        )

    def artifact_ref(self, key: str) -> ObjectRef:
        return ObjectRef(bucket=self.settings.object_storage_bucket, key=key)
