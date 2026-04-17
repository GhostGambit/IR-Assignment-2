import os
import json
import math
from collections import defaultdict
from preprocessing import preprocess

def build_vsm_index(docs_folder, stopwords):
    
    #Read all .txt files in docs_folder and build the VSM index.
    #Returns:tf, df, vocab, doc_map, doc_norms, N
    
    #files sorted in order for easier retrival
    files = sorted(
        [f for f in os.listdir(docs_folder) if f.endswith(".txt")],
        key=lambda x: int(x.replace(".txt", "")) if x.replace(".txt", "").isdigit() else x
    )

    N = len(files)
    print(f"[Indexer] Found {N} documents in '{docs_folder}'")

    
    tf = defaultdict(lambda: defaultdict(int))
    df = defaultdict(int)
    doc_map = {}

    for doc_id, filename in enumerate(files):
        doc_map[doc_id] = filename
        filepath = os.path.join(docs_folder, filename)
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()

        tokens = preprocess(text, stopwords)
        seen_terms = set()
        for term in tokens:
            tf[doc_id][term] += 1
            seen_terms.add(term)

        for term in seen_terms:
            df[term] += 1

    vocab = sorted(df.keys())
    print(f"[Indexer] Vocabulary size: {len(vocab)}")

    doc_norms = {}
    for doc_id in range(N):
        norm_sq = 0.0
        for term, count in tf[doc_id].items():
            idf = math.log10(N / df[term]) if df[term] > 0 else 0.0
            weight = count * idf
            norm_sq += weight * weight
        doc_norms[doc_id] = math.sqrt(norm_sq) if norm_sq > 0 else 0.0

    print(f"[Indexer] VSM index built. {N} docs, {len(vocab)} terms.")
    return tf, df, vocab, doc_map, doc_norms, N


def save_vsm_index(tf, df, vocab, doc_map, doc_norms, N):
    #create/open josn files to store both positional and inverted indexso they dont have 
    # to looked again and again hence reducing overhead
    # if File error it shows File Error
    tf_serial = {str(doc_id): dict(terms) for doc_id, terms in tf.items()}

    with open("vsm_tf.json", "w")      as f: json.dump(tf_serial,         f)
    with open("vsm_df.json", "w")      as f: json.dump(dict(df),           f)
    with open("vsm_vocab.json", "w")   as f: json.dump(vocab,              f)
    with open("vsm_docmap.json", "w")  as f: json.dump({str(k): v for k, v in doc_map.items()}, f)
    with open("vsm_norms.json", "w")   as f: json.dump({str(k): v for k, v in doc_norms.items()}, f)

    print("[Indexer] VSM index saved to disk.")


def load_vsm_index():
    #load index previously saved and if error opening  it shows File Error else index loaded
    with open("vsm_tf.json")     as f: tf_raw   = json.load(f)
    with open("vsm_df.json")     as f: df_raw   = json.load(f)
    with open("vsm_vocab.json")  as f: vocab    = json.load(f)
    with open("vsm_docmap.json") as f: dm_raw   = json.load(f)
    with open("vsm_norms.json")  as f: norm_raw = json.load(f)

    tf      = {int(doc_id): defaultdict(int, terms) for doc_id, terms in tf_raw.items()}
    df      = defaultdict(int, df_raw)
    doc_map = {int(k): v for k, v in dm_raw.items()}
    doc_norms = {int(k): v for k, v in norm_raw.items()}
    N       = len(doc_map)

    print(f"[Indexer] VSM index loaded. {N} docs, {len(vocab)} terms.")
    return tf, df, vocab, doc_map, doc_norms, N


def vsm_index_exists():
    #return true if all these file exsists if not main will promt to make these files
    files = ["vsm_tf.json", "vsm_df.json", "vsm_vocab.json",
             "vsm_docmap.json", "vsm_norms.json"]
    return all(os.path.exists(f) for f in files)
