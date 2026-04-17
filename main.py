import sys
import os
from preprocessing import load_stopwords
from indexer import build_vsm_index, save_vsm_index, load_vsm_index, vsm_index_exists
from query import vsm_query

DOCS_FOLDER    = "Trump_Speechs" # folder containing the 56 .txt speech files
STOPWORDS_FILE = "Stopword-List.txt"
ALPHA          = 0.005   

GOLD_QUERIES = [
    "massive inflow of refugees",
    "pakistan afghanistan",
    "Hillary Clinton",
    "personnel policies",
    "united plane",
    "develop solutions",
    "developments praised",
    "muslims",
    "American Energy Revolution",
    "Future of new America",
    "Hillary clinton is the worst looser",
    "no patience for injustice",
    "Global interests",
    "pakistan afghanistan aid",
    "biggest plane wanted hour",
    "near architect box",
    "peaceful change",
]

def print_results(results, verbose=False):
    if not results:
        print("  -> No documents matched (above alpha threshold).")
        return
    ids = [str(doc_id) for doc_id, _, _ in results]
    print(f"  -> {len(results)} doc(s) matched: {ids}")
    if verbose:
        for doc_id, fname, score in results[:10]:
            print(f"     [{doc_id:>3}] {fname:<25}  score={score:.4f}")
        if len(results) > 10:
            print(f"     ... and {len(results) - 10} more.")


def setup(stopwords):
    #load from the disk saved in json fil if dont exsist then create them.
    if vsm_index_exists():
        print("[Main] Saved VSM index found — loading from disk...")
        return load_vsm_index()

    print("[Main] No saved index — building VSM index from documents...")
    if not os.path.exists(DOCS_FOLDER):
        print(f"[ERROR] Folder '{DOCS_FOLDER}' not found.")
        print("  Place the 56 .txt speech files in a folder named 'Trump_Speechs'")
        sys.exit(1)

    tf, df, vocab, doc_map, doc_norms, N = build_vsm_index(DOCS_FOLDER, stopwords)
    save_vsm_index(tf, df, vocab, doc_map, doc_norms, N)
    return tf, df, vocab, doc_map, doc_norms, N


#cli mode if gui fails
def run_cli(tf, df, doc_map, doc_norms, N, stopwords):
    print("=" * 65)
    print("  GOLD STANDARD QUERIES — VSM Cosine Similarity")
    print("=" * 65)
    for i, q in enumerate(GOLD_QUERIES, 1):
        print(f"\nQ{i:02d}: {q}")
        results = vsm_query(q, tf, df, doc_map, doc_norms, N, stopwords, ALPHA)
        print_results(results, verbose=True)

    print("\n" + "=" * 65)
    print("  Type 'exit' to quit")
    print("  Enter any free-text query — results ranked by cosine similarity")
    print("=" * 65 + "\n")

    while True:
        try:
            raw = input("Query> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting!")
            break
        if raw.lower() in ("exit", "quit", "q", ""):
            print("Exiting!")
            break
        results = vsm_query(raw, tf, df, doc_map, doc_norms, N, stopwords, ALPHA)
        print_results(results, verbose=True)
        print()


#gui launcher if for any reason it fails back to cli mode
def try_launch_gui(tf, df, doc_map, doc_norms, N, stopwords):
    try:
        import tkinter as tk
        test = tk.Tk()
        test.withdraw()
        test.destroy()

        from gui import launch_gui
        print("Launching GUI window...")
        launch_gui(tf, df, doc_map, doc_norms, N, stopwords)

    except ImportError:
        print("tkinter not found. ")
        print("       Back to CLI mode.\n")
        run_cli(tf, df, doc_map, doc_norms, N, stopwords)

    except Exception as e:
        print(f"GUI failed: {e}")
        print("       Falling back to CLI mode.\n")
        run_cli(tf, df, doc_map, doc_norms, N, stopwords)




def main():
    stopwords = load_stopwords(STOPWORDS_FILE)
    tf, df, vocab, doc_map, doc_norms, N = setup(stopwords)
    print(f"[Main] Ready — {N} documents, {len(vocab)} unique terms, alpha={ALPHA}\n")

    if "--cli" in sys.argv:
        run_cli(tf, df, doc_map, doc_norms, N, stopwords)
    else:
        try_launch_gui(tf, df, doc_map, doc_norms, N, stopwords)


if __name__ == "__main__":
    main()


#   python main.py        → GUI (automatic)
#   python main.py --cli  → terminal only

