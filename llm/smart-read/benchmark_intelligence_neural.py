"""Optional pinned Jina code-token MaxSim on the same identifier-tier prefixes."""

import hashlib

from benchmark import timed
from benchmark_neural import ort_model, unit

REVISION = "516f4baf13dec4ddddda8631e019b5737c8bc250"
LENGTH = 64
BATCH = 8


def make_reranker(snapshot):
    import numpy as np

    if snapshot.name != REVISION:
        raise ValueError("expected the pinned local Jina code encoder")
    asset = snapshot / "onnx/model.onnx"
    infer = ort_model(asset, 1, LENGTH)
    vectors = {}

    def encode(text):
        outputs, encoded = infer(text)
        for arr, item in zip(outputs, encoded, strict=True):
            mask = np.asarray(item.attention_mask, dtype=bool) & ~np.asarray(item.special_tokens_mask, dtype=bool)
            yield unit(arr[mask])

    def rerank(query, ids, chunks):
        pending = [cid for cid in ids if cid not in vectors]

        def build():
            for i in range(0, len(pending), BATCH):
                batch = pending[i:i + BATCH]
                texts = ["\n".join((chunks[c][0], chunks[c][3], chunks[c][4]))[:2000] for c in batch]
                vectors.update(zip(batch, encode(texts), strict=True))

        def score():
            q, = encode([query])
            return {cid: float((q @ v.T).max(axis=1).mean()) if len(q) and len(v) else 0
                    for cid in ids for v in (vectors[cid],)}

        _, encode_ms = timed(build)
        scores, score_ms = timed(score)
        return scores, dict(new_candidates=len(pending), passage_encode_ms=encode_ms, query_and_maxsim_ms=score_ms,
                            token_matrix_bytes=sum(v.nbytes for v in vectors.values()))

    rerank.reset = vectors.clear
    digests = {}
    for path in (asset, snapshot / "tokenizer.json"):
        with path.open("rb") as f:
            digests[path.name] = hashlib.file_digest(f, "sha256").hexdigest()
    return rerank, dict(revision=REVISION, asset_sha256=digests, bytes=asset.stat().st_size,
                        length=LENGTH, batch=BATCH, threads=1)
