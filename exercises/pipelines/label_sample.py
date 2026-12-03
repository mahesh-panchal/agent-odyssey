"""The label_sample function from the Same Every Time quest, with a stub in place of a model.
call_model picks a random label, which stands in for a model that varies between runs.
Run: python3 label_sample.py            (uses the cache)
     python3 label_sample.py --no-cache (calls the stub every time)
     python3 label_sample.py --bad      (the stub returns a label outside the set)"""
import hashlib, json, logging, pathlib, random, sys

MODEL, PROMPT_VERSION = "model-x-2026-01", "v3"   # example values
LABELS = {"tumour", "normal", "cell line", "unknown"}
CACHE = pathlib.Path("cache")
logging.basicConfig(level=logging.WARNING, format="%(message)s")


def call_model(text):
    if "--bad" in sys.argv:
        return "Probably a tumour sample."
    return random.choice(sorted(LABELS))


def label_sample(text):
    key = hashlib.sha256(f"{MODEL}|{PROMPT_VERSION}|{text}".encode()).hexdigest()
    path = CACHE / f"{key}.json"
    if "--no-cache" not in sys.argv and path.exists():     # 1. cache
        return json.loads(path.read_text())["label"]
    label = call_model(text).strip().lower()
    if label not in LABELS:                                # 2. validate
        raise ValueError(f"bad label {label!r} for {text!r}")
    logging.warning("model=%s prompt=%s input=%s label=%s", MODEL, PROMPT_VERSION, key[:12], label)  # 3. log
    CACHE.mkdir(exist_ok=True)
    path.write_text(json.dumps({"label": label}))
    return label


if __name__ == "__main__":
    print(label_sample("liver carcinoma biopsy"))
