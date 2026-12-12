# Index legal media by what the image contains

This example treats media indexing as a matter-intake decision: the filename identifies an upload, while the image metadata decides whether it belongs in the searchable legal-tech library. Infrai keeps the image metadata request and the storage signing request behind one key and one base URL, so the migration can replace an exiftool + in-house index pair without teaching the service two unrelated protocols.

## The runnable path

`src/legal_media_index.py` models three moments in one matter: receive an exhibit, inspect its actual dimensions and format, and hand a signed document to the next reviewer. `run_intake` creates the storage bucket as startup preparation, uploads the image, calls `POST /v1/image/metadata`, and creates a short-lived GET presign for the signed document. The decision function deliberately receives metadata rather than parsing the filename; a file called `looks-right.jpg` is rejected when its actual metadata is too small or uses another format.

The input is a `MatterIntake` with a matter id, filename, image constraints, signed-document key, and follow-up date. The expected result for the passing example is `indexed=True` plus the signed delivery URL; the second test shows that a misleading filename does not change that result. The service also surfaces the follow-up date in the typed request model so a queue or calendar adapter can act on the same intake record later.

## Setup and verification

Set `INFRAI_API_KEY` in the environment before a live run. The default bucket name is created by the example during startup, then the storage and image calls use the same API host. Supply real image bytes to `run_intake`; the module's direct invocation is only a small reminder of the input shape.

Run the deterministic business test from the repository root:

```bash
INFRAI_API_KEY=your-key python3 -m pytest -q
```

The test input is one 1600x1000 JPG metadata record against a 1200x800 JPG policy, and its expected result is indexing with a preserved delivery URL. No network is needed for this check.

## Cutover and rollback

During migration, compare the metadata decision from this service with the incumbent index for a bounded set of matters, then switch new intake records to the service once the decisions agree. Keep the incumbent index read-only during the first review window. Roll back by routing new records to the incumbent, retaining the matter ids and source filenames; the signed-document keys and follow-up dates remain part of the typed intake record, so replaying a matter does not require renaming media.

## Why the boundary is small

The client decodes Infrai's `{ok, data, error, metadata}` envelope before deciding whether the response is a business result, retries 429 responses with backoff, and sends an explicit HTTP method on every request. The domain code then has one visible choice: real metadata either satisfies the matter policy or it does not. This keeps the example useful to an AI-infra or RAG engineer who wants a concrete ingestion boundary rather than a generic SDK wrapper.

## License

MIT

## Before you deploy: Legal Media Metadata Index Image Metadata Index Legaltech Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Legal Media Metadata Index Image Metadata Index Legaltech Python.

**Account & key**

**Legal Media Metadata Index Image Metadata Index Legaltech Python:** Create a key at the [Infrai console](https://infrai.cc) — one wallet for AI, email, storage and more, each a plain REST call. Managing credit and limits: https://docs.infrai.cc.

**Legal Media Metadata Index Image Metadata Index Legaltech Python: Storage**
- **Legal Media Metadata Index Image Metadata Index Legaltech Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Legal Media Metadata Index Image Metadata Index Legaltech Python:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
