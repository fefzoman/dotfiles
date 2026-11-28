"""Local-only pinned preview encoders and token scoring."""

import hashlib
import json
import os
import stat
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import smart_read as sr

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


BLINK = "0b033346145bfcc95b81658349da73c50abfc7a3"
JINA = "516f4baf13dec4ddddda8631e019b5737c8bc250"
ASSETS = {
    "blink": {
        "config.json": (84, "07b3e49b8367ff035905f8aafeddbcdaad03199e56611158ba1fc68f619f5387"),
        "model.safetensors": (16_000_088, "afaf3ca9c7b23fe7f15f2b815b3c506f2aa2440c0d0482a2d5c2e453c09aa625"),
        "tokenizer.json": (1_002_172, "858f1a721536c519d0ed6baf4e3827b846f8e1a7251a2148da3d5717a8febb2b"),
    },
    "jina": {
        "onnx/model.onnx": (650_000_000, "63363fc178428b74620c6f3780cbc7191883fa5c7f84c0945c45eb5c4256733b"),
        "tokenizer.json": (3_000_000, "b01c78a902aa4facb2f47f95449f48e2f7bbfea5d2472ee2f6ce92323c6f86e5"),
    },
}
FORMATS = {"blink": ("<f4", 256, 2, 2), "jina": ("<f2", 768, 0, 64)}
SETTINGS = {"blink": "dual-source-2000-v1", "jina": "path-symbol-body-2000-mask-unit-64-v1"}
PACKAGES = {"blink": ("model2vec", "safetensors"), "jina": ("onnxruntime",)}
BATCH = 8
QUERY_CHARS = 8192


def asset_state(path):
    info = path.stat()
    if not stat.S_ISREG(info.st_mode):
        raise OSError("not a regular file")
    return sr.file_signature(info)


def assets(name):
    setting = f"SMART_READ_{name.upper()}_DIR"
    raw = os.environ.get(setting)
    if not raw:
        raise sr.EmbeddingError(f"{name} assets not configured ({setting})")
    try:
        versions = {p: version(p) for p in (*PACKAGES[name], "numpy", "tokenizers")}
    except PackageNotFoundError as exc:
        raise sr.EmbeddingError(f"{name} dependency missing ({exc.name})") from None
    if name == "blink" and versions["model2vec"] != "0.10.0":
        raise sr.EmbeddingError("blink requires Model2Vec 0.10.0")
    state = {}
    try:
        root = Path(raw).expanduser().resolve()
        for relative, (limit, expected) in ASSETS[name].items():
            path = root / relative
            before = asset_state(path)
            if int(before.rsplit(":", 1)[1]) > limit:
                raise OSError("asset size limit")
            with open(path, "rb", opener=lambda p, f: os.open(p, f | os.O_NONBLOCK)) as stream:
                if sr.file_signature(os.fstat(stream.fileno())) != before:
                    raise OSError("asset changed")
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            if digest != expected or asset_state(path) != before:
                raise OSError("asset digest mismatch")
            state[path] = before
    except OSError:
        raise sr.EmbeddingError(f"{name} assets missing, changed or not the pinned snapshot") from None
    identity = hashlib.sha256(json.dumps(
        [ASSETS[name], FORMATS[name], SETTINGS[name], versions], sort_keys=True).encode()).hexdigest()
    return identity, root, state


def check_assets(name, state):
    try:
        if all(asset_state(p) == sig for p, sig in state.items()):
            return
    except OSError:
        pass
    raise sr.EmbeddingError(f"{name} assets changed; retry with the original pinned files")


def encoder(name, verified):
    _, root, state = verified
    try:
        if name == "blink":
            from model2vec import StaticModel
            from safetensors.numpy import load
            from tokenizers import Tokenizer

            tensors = load((root / "model.safetensors").read_bytes())
            config = json.loads((root / "config.json").read_bytes())
            model = StaticModel(tensors["embeddings"], Tokenizer.from_file(str(root / "tokenizer.json")),
                                config=config, normalize=config["normalize"], max_length=config["max_length"],
                                weights=tensors.get("weights"), token_mapping=tensors.get("mapping"))

            def encode(texts):
                return model.encode(texts, use_multiprocessing=False)
        else:
            infer = ort_model(root / "onnx/model.onnx", 1, FORMATS["jina"][3])

            def encode(texts):
                import numpy as np

                vectors, items = infer(texts)
                return [unit(v[np.asarray(t.attention_mask, bool) & ~np.asarray(t.special_tokens_mask, bool)])
                        for v, t in zip(vectors, items, strict=True)]
    except Exception as exc:
        raise sr.EmbeddingError(f"{name} encoder failed to load ({type(exc).__name__})") from None

    def checked(texts):
        check_assets(name, state)
        try:
            result = encode(texts)
        except Exception as exc:
            raise sr.EmbeddingError(f"{name} encoding failed ({type(exc).__name__})") from None
        check_assets(name, state)
        return result

    check_assets(name, state)
    return checked


def maxsim(query, passage):
    return float((query @ passage.T).max(axis=1).mean()) if len(query) and len(passage) else 0.
