"""Offline, independent dense, storage, late-interaction and cross-encoder experiments."""

import argparse
import hashlib
import json
import os
import resource
import statistics
import sys
import tempfile
from collections import defaultdict
from contextlib import closing
from pathlib import Path

from benchmark import latency, load_cases, package, prepare_corpus, timed
from benchmark_retrieval import prepare
from benchmark_semantic import MODELS
from benchmark_v3 import BLINK, V2, common_output, engine, scores

BGE = "5c38ec7c405ec4b44b94cc5a9bb96e735b38267a"
MINILM = "233902d25c440f23af6f7d6e94d2946bac0bee0a"
POTION = "e9d2a44ca6a05ac6685f3b23709ea57eb7352d5b"
SPLADE = "600ce23fd7611e71694fcf724f46778f1ad24c1c"
BGE_QUERY = "Represent this sentence for searching relevant passages: "


def ort_model(path, threads, length):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer

    options = ort.SessionOptions()
    options.intra_op_num_threads = threads
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(str(path), sess_options=options, providers=["CPUExecutionProvider"])
    tokenizer = Tokenizer.from_file(str(path.parents[1] / "tokenizer.json"))
    tokenizer.enable_truncation(length)
    tokenizer.enable_padding(pad_id=0, pad_token="[PAD]")
    keys = {tensor.name for tensor in session.get_inputs()}

    def infer(items):
        encoded = tokenizer.encode_batch(items)
        all_inputs = {"input_ids": [x.ids for x in encoded], "attention_mask": [x.attention_mask for x in encoded],
                      "token_type_ids": [x.type_ids for x in encoded]}
        output, = session.run(None, {k: np.asarray(all_inputs[k], dtype=np.int64) for k in keys})
        return output, encoded

    return infer


def unit(x):
    import numpy as np

    x = np.asarray(x, dtype=np.float32)
    norm = np.linalg.norm(x, axis=-1, keepdims=True)
    return np.divide(x, norm, out=np.zeros_like(x), where=norm != 0)


def run(args, sr, root, cases, db):
    import numpy as np

    chunks, _ = prepare(db, sr, root)
    ids = list(sorted(chunks))
    items = [f"{p}\n{s}\n{t}"[:2000] for p, _, _, s, t, _ in map(chunks.get, ids)]
    if args.recipe == "body":
        items = [chunks[c][4][:2000] for c in ids]
    arm = args.arm
    depths = (10, 20, 50, 100) if arm == "jina-maxsim" else (10, 20, 50)
    revision = {"blink": BLINK, "potion": POTION, "bge": BGE, "maxsim": BGE, "cross": MINILM, "splade": SPLADE,
                "jina": MODELS["jina"][1], "jina-maxsim": MODELS["jina"][1]}[arm]
    if args.snapshot.name != revision:
        raise ValueError(f"expected pinned local snapshot {revision}")
    static = arm in ("blink", "potion")
    asset = args.snapshot / ("model.safetensors" if static else "onnx/model_qint8_arm64.onnx"
                             if arm == "cross" else "onnx/model.onnx")
    if arm == "jina":
        from fastembed import TextEmbedding

        model, load_ms = timed(TextEmbedding, MODELS["jina"][0], threads=args.threads,
                               cache_dir=str(sr.CACHE / "models"), specific_model_path=str(args.snapshot),
                               local_files_only=True, lazy_load=True)

        def encode(batch):
            return list(model.embed(batch, batch_size=args.batch))
    elif static:
        from model2vec import StaticModel

        model, load_ms = timed(StaticModel.from_pretrained, args.snapshot, normalize=False)

        def encode(batch):
            return model.encode(batch, use_multiprocessing=False)
    else:
        infer, load_ms = timed(ort_model, asset, args.threads, args.length)

        def encode(batch):
            return infer(batch)[0][:, 0, :]

    with asset.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    rows, tokens, postings = [], {}, defaultdict(list)
    matrix = half = quantized = None
    seed = seed_matrix = None
    seed_ms = 0
    if args.seed_blink:
        from model2vec import StaticModel

        def setup_seed():
            model = StaticModel.from_pretrained(args.seed_blink, normalize=False)
            return model, unit(model.encode(items, use_multiprocessing=False))

        (seed, seed_matrix), seed_ms = timed(setup_seed)

    def token_vectors(outputs, encoded):
        return [unit(np.asarray([vec for vec, mask, special in zip(arr, item.attention_mask,
                                                                  item.special_tokens_mask)
                                 if mask and not special], dtype=np.float32).reshape(-1, arr.shape[-1]))
                for arr, item in zip(outputs, encoded)]

    def sparse(batch):
        raw, enc = infer(batch)
        mask = np.asarray([x.attention_mask for x in enc], dtype=bool)
        pool = (np.log1p(np.maximum(raw, 0)) * mask[..., None]).max(axis=1)
        return [[(int(i), float(x[i])) for i in np.argsort(-x, kind="stable")[:128] if x[i] > 0] for x in pool]

    def build():
        if arm == "cross":
            return None
        if arm in ("maxsim", "jina-maxsim"):
            for i in range(0, len(ids), args.batch):
                vecs = token_vectors(*infer(items[i:i + args.batch]))
                tokens.update(zip(ids[i:i + args.batch], vecs))
            return None
        if arm == "splade":
            for start in range(0, len(ids), args.batch):
                for pos, vec in enumerate(sparse(items[start:start + args.batch]), start):
                    for term, weight in vec:
                        postings[term].append((pos, weight))
            return None
        if args.recipe == "dual":
            titles = [f"{p}\n{s}" for p, _, _, s, _, _ in map(chunks.get, ids)]
            bodies = [chunks[c][4][:2000] for c in ids]
            return unit(0.25 * unit(encode(titles)) + 0.75 * unit(encode(bodies)))
        return unit(np.vstack([encode(items[i:i + args.batch]) for i in range(0, len(ids), args.batch)]))

    matrix, index_ms = timed(build)
    if matrix is not None:
        expected = {"bge": 384, "jina": 768}.get(arm, 256)
        if matrix.shape != (len(ids), expected) or not np.isfinite(matrix).all():
            raise ValueError(f"unexpected model output: {matrix.shape}")
        half = matrix.astype(np.float16)
        quantized = np.rint(matrix * 127).astype(np.int8)

    def fused(query):
        lex, tri = sr.lexical(db, query, None), sr.trigram(db, query, None)
        boosts = sr.lexical_boosts(db, query, None, [lex, tri])
        return lex, tri, boosts, sr.rrf([lex, tri], boosts=boosts)

    def dense_order(sim):
        return [ids[i] for i in np.argsort(-sim, kind="stable")[:sr.CANDIDATES]]

    for case in cases:
        query = case["query"]
        lex, tri, boosts, base = fused(query)
        rankings, elapsed = {"lexical": base}, {}
        dense_seed = []
        if seed is not None:
            dense_seed = dense_order(seed_matrix @ unit(seed.encode([query], use_multiprocessing=False))[0])
            base = sr.rrf([lex, tri, dense_seed], boosts=boosts)
            rankings["blink_hybrid"] = base
        if matrix is not None:
            def query_vector():
                if arm == "jina":
                    return unit(next(iter(model.query_embed([query]))))
                return unit(encode([BGE_QUERY + query if arm == "bge" else query]))[0]

            vector, elapsed["encode"] = timed(query_vector)
            exact, elapsed["float32"] = timed(lambda: dense_order(matrix @ vector))
            rankings.update(semantic=exact, hybrid=sr.rrf([lex, tri, exact], boosts=boosts))
            rankings["float16"], elapsed["float16"] = timed(lambda: dense_order(half.astype(np.float32) @ vector))
            # shortlist using quantized dot products; restore exact cosine on the shortlist
            def rerank_int8():
                sim = quantized.astype(np.float32) @ vector
                top = np.argsort(-sim, kind="stable")[:100]
                return [ids[i] for i in top[np.argsort(-(matrix[top] @ vector), kind="stable")][:sr.CANDIDATES]]

            rankings["int8_exact"], elapsed["int8_exact"] = timed(rerank_int8)
        elif arm == "splade":
            def sparse_order():
                sim = np.zeros(len(ids), dtype=np.float32)
                for token, weight in sparse([query])[0]:
                    for i, doc_weight in postings.get(token, ()):
                        sim[i] += weight * doc_weight
                return [ids[i] for i in np.argsort(-sim, kind="stable")[:50] if sim[i] > 0]

            found, elapsed["sparse"] = timed(sparse_order)
            rankings["sparse"] = found
            rankings["sparse_lexical"] = sr.rrf([lex, tri, found], weights=(0.7, 0.3, 0.7), boosts=boosts)
            if dense_seed:
                rankings["sparse_hybrid"] = sr.rrf([lex, tri, dense_seed, found], weights=(0.7, 0.3, 1.0, 0.7), boosts=boosts)
        elif base:
            for depth in depths:
                prefix = base[:depth]

                def neural():
                    if arm == "cross":
                        raw, _ = infer([(query, chunks[c][4]) for c in prefix])
                        return raw.reshape(-1)
                    qtokens, = token_vectors(*infer([query]))
                    return [float((qtokens @ tokens[c].T).max(axis=1).mean()) if len(tokens[c]) and len(qtokens)
                            else -1.0 for c in prefix]

                raw, elapsed[str(depth)] = timed(neural)
                neural_rank = [prefix[i] for i in np.argsort(-np.asarray(raw), kind="stable")]
                rankings[f"neural{depth}"] = neural_rank + base[depth:]
                rankings[f"blend{depth}"] = sr.rrf([prefix, neural_rank], weights=(1.0, 1.0)) + base[depth:]
        if not base and arm in ("maxsim", "cross", "jina-maxsim"):
            rankings.update({f"{kind}{depth}": [] for depth in depths for kind in ("neural", "blend")})
        values = {}
        for key, ranked in rankings.items():
            hits = sr.unique_hits(db, ranked, 10)
            spans = [(h.path, h.start, h.end) for h in hits]
            values[key] = {"ranked": scores(spans, case),
                           "displayed": scores(common_output(root, spans, 1024), case)}
        rows.append({**case, "ms": elapsed, "profiles": values})
    return {"rows": rows, "asset_sha256": digest, "model_revision": revision, "asset_bytes": asset.stat().st_size,
            "load_ms": load_ms, "index_ms": index_ms, "seed_index_ms": seed_ms, "chunks": len(ids), "threads": args.threads,
            "length": args.length, "batch": args.batch, "recipe": args.recipe, "storage_bytes": {
                "float32": matrix.nbytes, "float16": half.nbytes, "int8": quantized.nbytes,
            } if matrix is not None else {"token_vectors": sum(m.nbytes for m in tokens.values()),
                                          "sparse_packed_postings": 8 * sum(len(p) for p in postings.values())}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("blink", "potion", "bge", "jina", "maxsim", "jina-maxsim", "cross", "splade"))
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--length", type=int, default=128)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--threads", type=int, default=2)
    parser.add_argument("--recipe", choices=("path-symbol-body", "body", "dual"), default="path-symbol-body")
    parser.add_argument("--seed-blink", type=Path, help="use Blink hybrid candidates for cross, MaxSim or SPLADE")
    args = parser.parse_args()
    if not (args.snapshot.is_dir() and 1 <= args.threads and 1 <= args.batch and 16 <= args.length <= 512):
        parser.error("expected local model snapshot, positive thread/batch counts and length of 16–512")
    if args.seed_blink and (args.seed_blink.name != BLINK or args.arm not in ("maxsim", "jina-maxsim", "cross", "splade")):
        parser.error("--seed-blink requires the pinned Blink snapshot and a second-stage or sparse arm")
    if args.recipe != "path-symbol-body" and args.arm not in ("blink", "potion"):
        parser.error("representation ablations use a static encoder")
    os.environ.update(HF_HUB_OFFLINE="1", SMART_READ_SQL_PARSER="regex")
    with tempfile.TemporaryDirectory(prefix="smart-read-neural-") as tmp:
        work = Path(tmp)
        sr, _ = engine(work, V2)
        cases = load_cases()
        root = prepare_corpus(work, cases)
        with closing(sr.connect(root)) as db:
            report = run(args, sr, root, cases, db)
    rows = report["rows"]
    report["summary"] = {}
    for group in ("all", "conceptual"):
        relevant = [r for r in rows if r["split"] == "heldout" and r["targets"]
                    and (group == "all" or r["category"] == group)]
        report["summary"][group] = {key: {
            "n": len(relevant), "ranked_r5": statistics.mean(r["profiles"][key]["ranked"]["recall5"] for r in relevant),
            "ndcg": statistics.mean(r["profiles"][key]["ranked"]["ndcg10"] for r in relevant),
            "displayed_r5": statistics.mean(r["profiles"][key]["displayed"]["recall5"] for r in relevant),
        } for key in relevant[0]["profiles"]}
    report["latency"] = {key: latency([r["ms"][key] for r in rows if key in r["ms"]])
                         for key in {k for r in rows for k in r["ms"]}}
    report["peak_rss_bytes"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * (1 if sys.platform == "darwin" else 1024)
    report["packages"] = {p: package(p) for p in ("numpy", "onnxruntime", "tokenizers", "model2vec")}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
