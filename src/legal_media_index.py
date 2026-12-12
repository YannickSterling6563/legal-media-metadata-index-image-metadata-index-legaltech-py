"""A small legal-media intake workflow using Infrai's REST surface."""
from __future__ import annotations
import base64, json, os, time
from dataclasses import dataclass
from datetime import date
from typing import Any, Callable
from urllib import request

class InfraiError(RuntimeError):
    def __init__(self, error: dict[str, Any], status: int):
        super().__init__(str(error)); self.error, self.status = error, status

@dataclass(frozen=True)
class MatterIntake:
    matter_id: str; filename: str; image: str; width: int; height: int; format: str
    signed_document_key: str; follow_up_on: date

@dataclass(frozen=True)
class IndexDecision:
    matter_id: str; indexed: bool; reason: str; delivery_url: str | None

class InfraiClient:
    def __init__(self, key: str | None = None, opener: Callable[..., Any] = request.urlopen):
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = "https://api.infrai.cc/v1"
        self.opener = opener

    def call(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode()
        headers = {"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"}
        for attempt in range(4):
            req = request.Request(self.base_url + path, data=payload, headers=headers, method=method)
            try:
                with self.opener(req, timeout=30) as response:
                    status, env = response.status, json.loads(response.read().decode())
            except Exception as exc:
                if getattr(exc, "code", 0) == 429 and attempt < 3:
                    time.sleep(int(getattr(exc, "headers", {}).get("Retry-After", 2 ** attempt))); continue
                raise
            if not env.get("ok"):
                raise InfraiError(env.get("error", {}), status)
            if status == 429 and attempt < 3:
                time.sleep(2 ** attempt); continue
            return env.get("data", {})
        raise RuntimeError("request retry budget exhausted")

    def prepare_bucket(self, bucket: str) -> dict[str, Any]:
        return self.call("POST", "/storage/bucket/create", {"name": bucket})

    def upload_image(self, content: bytes, filename: str) -> dict[str, Any]:
        return self.call("POST", "/image/upload", {"file": base64.b64encode(content).decode(), "filename": filename})

    def metadata(self, image: str) -> dict[str, Any]:
        return self.call("POST", "/image/metadata", {"image": image})

    def signed_download(self, bucket: str, key: str) -> str:
        result = self.call("POST", f"/storage/object/presign/{bucket}/{key}", {"op": "get", "expires_seconds": 900})
        return result["url"]

def decide_index(matter: MatterIntake, metadata: dict[str, Any], delivery_url: str | None) -> IndexDecision:
    indexed = (int(metadata.get("width", 0)) >= matter.width and int(metadata.get("height", 0)) >= matter.height
               and str(metadata.get("format", "")).lower() == matter.format.lower())
    reason = "metadata matches the matter index policy" if indexed else "metadata does not meet the matter index policy"
    return IndexDecision(matter.matter_id, indexed, reason, delivery_url if indexed else None)

def run_intake(matter: MatterIntake, content: bytes, bucket: str = "legal-media") -> IndexDecision:
    client = InfraiClient(); client.prepare_bucket(bucket)
    uploaded = client.upload_image(content, matter.filename)
    metadata = client.metadata(uploaded["image"])
    return decide_index(matter, metadata, client.signed_download(bucket, matter.signed_document_key))

if __name__ == "__main__":
    print("Run run_intake with signed media bytes for a MatterIntake record")
