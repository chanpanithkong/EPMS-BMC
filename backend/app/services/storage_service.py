import hashlib
import os
from pathlib import Path
from typing import Tuple
import boto3
from botocore.client import Config

from app.core.config import settings
from app.core.exceptions import bad_request

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".pdf"}
LOCAL_FALLBACK_DIR = Path("/tmp/epms_evidence_storage")


def matches_magic_bytes(ext: str, data: bytes) -> bool:
    """SEC-24 / Attachment Security: Verify binary signature matches declared extension."""
    e = ext.lower()
    if e in (".jpg", ".jpeg"):
        return data.startswith(b"\xff\xd8\xff")
    if e == ".png":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    if e == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if e == ".pdf":
        return data.startswith(b"%PDF-")
    return False


def validate_upload(filename: str, data: bytes, max_bytes: int = 10 * 1024 * 1024) -> Tuple[str, str]:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise bad_request("ERR_INVALID_FILE_TYPE", f"Unsupported file extension: {ext}")
    if len(data) == 0 or len(data) > max_bytes:
        raise bad_request("ERR_INVALID_FILE_SIZE", "File is empty or exceeds 10 MB limit")
    if not matches_magic_bytes(ext, data):
        raise bad_request(
            "ERR_INVALID_FILE_SIGNATURE",
            f"File binary header does not match extension {ext}",
        )
    digest = hashlib.sha256(data).hexdigest()
    return ext, digest


def _s3_client(public: bool = False):
    endpoint = settings.MINIO_PUBLIC_ENDPOINT if public else settings.MINIO_ENDPOINT
    scheme = "https" if settings.MINIO_USE_SSL else "http"
    return boto3.client(
        "s3",
        endpoint_url=f"{scheme}://{endpoint}",
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )


def ensure_bucket() -> bool:
    try:
        client = _s3_client()
        existing = [b["Name"] for b in client.list_buckets().get("Buckets", [])]
        if settings.MINIO_BUCKET not in existing:
            client.create_bucket(Bucket=settings.MINIO_BUCKET)
        return True
    except Exception:
        return False


def put_object_bytes(object_key: str, data: bytes, content_type: str = "application/octet-stream") -> bool:
    try:
        ensure_bucket()
        client = _s3_client()
        client.put_object(
            Bucket=settings.MINIO_BUCKET,
            Key=object_key,
            Body=data,
            ContentType=content_type,
        )
        return True
    except Exception:
        LOCAL_FALLBACK_DIR.mkdir(parents=True, exist_ok=True)
        dest = LOCAL_FALLBACK_DIR / object_key.replace("/", "_")
        dest.write_bytes(data)
        return False


def get_object_bytes(object_key: str) -> bytes | None:
    try:
        client = _s3_client()
        resp = client.get_object(Bucket=settings.MINIO_BUCKET, Key=object_key)
        return resp["Body"].read()
    except Exception:
        dest = LOCAL_FALLBACK_DIR / object_key.replace("/", "_")
        if dest.exists():
            return dest.read_bytes()
        return None


def generate_presigned_url(object_key: str, expires_seconds: int = 900) -> str:
    """15-minute (900s) AWS SigV4 query-signed URL for private evidence retrieval (SEC-24)."""
    try:
        client = _s3_client(public=True)
        return client.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.MINIO_BUCKET, "Key": object_key},
            ExpiresIn=expires_seconds,
        )
    except Exception:
        return f"/api/v1/attachments/local/{os.path.basename(object_key)}"


def check_minio_health() -> dict:
    try:
        client = _s3_client()
        client.list_buckets()
        return {"status": "UP", "bucket": settings.MINIO_BUCKET}
    except Exception as exc:
        return {"status": "DEGRADED", "detail": str(exc)[:120]}
