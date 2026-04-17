import tkinter as tk
from tkinter import ttk, scrolledtext
from query import vsm_query, ALPHA

# ── Colour palette (same as A1) ───────────────────────────────────────────────
BG       = "#0d1117"
PANEL    = "#161b22"
BORDER   = "#30363d"
ACCENT   = "#f78166"
ACCENT2  = "#58a6ff"
TEXT     = "#e6edf3"
TEXT_DIM = "#8b949e"
SUCCESS  = "#3fb950"
WARN     = "#d29922"
FONT_MONO  = ("Courier New", 11)
FONT_BODY  = ("Georgia", 11)
FONT_TITLE = ("Georgia", 20, "bold")
FONT_LABEL = ("Georgia", 10)
FONT_SMALL = ("Courier New", 9)


EXAMPLE_QUERIES = [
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


def launch_gui(tf, df, doc_map, doc_norms, N, stopwords):
    """Build and display the VSM search GUI window."""

    root = tk.Tk()
    root.title("CS4051 — Vector Space Model IR")
    root.configure(bg=BG)
    root.geometry("1020x740")
    root.minsize(820, 580)

    # ── Header ────────────────────────────────────────────────────────
    header = tk.Frame(root, bg=BG, pady=14)
    header.pack(fill="x", padx=24)

    tk.Label(
        header, text="📐  Vector Space Model — IR",
        font=FONT_TITLE, bg=BG, fg=TEXT
    ).pack(side="left")

    tk.Label(
        header,
        text=f"{N} docs  •  cosine similarity  •  α = {ALPHA}",
        font=FONT_LABEL, bg=BG, fg=TEXT_DIM
    ).pack(side="right", pady=8)

    tk.Frame(root, bg=BORDER, height=1).pack(fill="x")

    # ── Body: sidebar + right panel ───────────────────────────────────
    body = tk.Frame(root, bg=BG)
    body.pack(fill="both", expand=True)

    # LEFT sidebar — example queries
    sidebar = tk.Frame(body, bg=PANEL, width=240)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar, text="Example Queries",
        font=("Georgia", 11, "bold"), bg=PANEL, fg=TEXT_DIM,
        anchor="w", padx=14, pady=10
    ).pack(fill="x")
    tk.Frame(sidebar, bg=BORDER, height=1).pack(fill="x", padx=10)

    eg_canvas = tk.Canvas(sidebar, bg=PANEL, highlightthickness=0)
    eg_scroll = tk.Scrollbar(sidebar, orient="vertical", command=eg_canvas.yview)
    eg_frame  = tk.Frame(eg_canvas, bg=PANEL)
    eg_frame.bind("<Configure>", lambda e: eg_canvas.configure(
        scrollregion=eg_canvas.bbox("all")))
    eg_canvas.create_window((0, 0), window=eg_frame, anchor="nw")
    eg_canvas.configure(yscrollcommand=eg_scroll.set)
    eg_canvas.pack(side="left", fill="both", expand=True)
    eg_scroll.pack(side="right", fill="y")

    def load_example(q):
        query_var.set(q)
        run_query()

    for q in EXAMPLE_QUERIES:
        btn = tk.Button(
            eg_frame, text=q,
            font=FONT_SMALL, bg=PANEL, fg=ACCENT2,
            activebackground="#1f2937", activeforeground=ACCENT2,
            relief="flat", anchor="w", padx=12, pady=4,
            cursor="hand2", wraplength=210, justify="left",
            command=lambda qq=q: load_example(qq)
        )
        btn.pack(fill="x", pady=1)
        btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#1f2937"))
        btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=PANEL))

    # RIGHT content area
    right = tk.Frame(body, bg=BG)
    right.pack(side="left", fill="both", expand=True)

    # ── Query input row ────────────────────────────────────────────────
    input_frame = tk.Frame(right, bg=BG, pady=12)
    input_frame.pack(fill="x", padx=20)

    tk.Label(input_frame, text="Enter Query",
             font=("Georgia", 10, "bold"), bg=BG, fg=TEXT_DIM).pack(anchor="w")

    query_row = tk.Frame(input_frame, bg=BG)
    query_row.pack(fill="x", pady=(4, 0))

    query_var = tk.StringVar()

    entry_bg = tk.Frame(query_row, bg=ACCENT, padx=1, pady=1)
    entry_bg.pack(side="left", fill="x", expand=True)

    entry = tk.Entry(
        entry_bg, textvariable=query_var,
        font=FONT_MONO, bg=PANEL, fg=TEXT,
        insertbackground=ACCENT, relief="flat", bd=8
    )
    entry.pack(fill="x")
    entry.focus()

    # Alpha threshold slider
    alpha_frame = tk.Frame(input_frame, bg=BG)
    alpha_frame.pack(fill="x", pady=(8, 0))

    tk.Label(alpha_frame, text="Alpha threshold:",
             font=FONT_LABEL, bg=BG, fg=TEXT_DIM).pack(side="left")

    alpha_var = tk.DoubleVar(value=ALPHA)
    alpha_label = tk.Label(alpha_frame, text=f"{ALPHA:.3f}",
                           font=FONT_SMALL, bg=BG, fg=ACCENT, width=6)
    alpha_label.pack(side="left", padx=(6, 0))

    def update_alpha(val):
        v = round(float(val), 3)
        alpha_label.configure(text=f"{v:.3f}")

    alpha_slider = tk.Scale(
        alpha_frame, from_=0.001, to=0.1, resolution=0.001,
        orient="horizontal", variable=alpha_var,
        bg=BG, fg=TEXT_DIM, troughcolor=PANEL,
        highlightthickness=0, length=180, showvalue=False,
        command=update_alpha
    )
    alpha_slider.pack(side="left", padx=(4, 0))

    # Top-K selector
    tk.Label(alpha_frame, text="  Top-K:", font=FONT_LABEL, bg=BG, fg=TEXT_DIM).pack(side="left")
    topk_var = tk.StringVar(value="All")
    topk_menu = ttk.Combobox(
        alpha_frame, textvariable=topk_var,
        values=["All", "5", "10", "20", "30"],
        width=6, state="readonly", font=FONT_SMALL
    )
    topk_menu.pack(side="left", padx=(4, 0))

    def run_query(event=None):
        q = query_var.get().strip()
        if not q:
            return

        alpha = alpha_var.get()
        topk_str = topk_var.get()
        top_k = None if topk_str == "All" else int(topk_str)

        results_box.configure(state="normal")
        results_box.delete("1.0", "end")

        try:
            results = vsm_query(q, tf, df, doc_map, doc_norms, N, stopwords, alpha, top_k)
            count = len(results)

            results_box.insert("end", "Query:   ", "label")
            results_box.insert("end", f"{q}\n", "query")
            results_box.insert("end", "Alpha:   ", "label")
            results_box.insert("end", f"{alpha:.3f}   ", "dim")
            results_box.insert("end", "Matched: ", "label")
            results_box.insert("end", f"{count} document(s)\n\n", "count")

            if count == 0:
                results_box.insert("end", "  No documents matched above the alpha threshold.\n", "dim")
                results_box.insert("end", "  Try lowering the alpha slider.\n", "dim")
            else:
                # Doc ID list
                ids = [str(doc_id) for doc_id, _, _ in results]
                results_box.insert("end", "Doc IDs:\n", "label")
                results_box.insert("end", f"  {ids}\n\n", "ids")

                # Ranked table header
                results_box.insert("end", f"  {'Rank':<6}{'DocID':<8}{'Score':<10}Filename\n", "header")
                results_box.insert("end", "  " + "─" * 52 + "\n", "dim")

                for rank, (doc_id, fname, score) in enumerate(results, 1):
                    results_box.insert("end", f"  {rank:<6}", "dim")
                    results_box.insert("end", f"{doc_id:<8}", "docid")
                    # Colour-code score: green=high, yellow=medium, dim=low
                    score_tag = "score_hi" if score >= 0.1 else ("score_md" if score >= 0.02 else "score_lo")
                    results_box.insert("end", f"{score:<10.4f}", score_tag)
                    results_box.insert("end", f"{fname}\n", "fname")

        except Exception as e:
            results_box.insert("end", f"Error: {e}\n", "error")

        results_box.configure(state="disabled")

    entry.bind("<Return>", run_query)

    run_btn = tk.Button(
        query_row, text="Search",
        font=("Georgia", 11, "bold"),
        bg=ACCENT, fg="#0d1117",
        activebackground="#e05a45",
        relief="flat", padx=18, pady=4,
        cursor="hand2", command=run_query
    )
    run_btn.pack(side="left", padx=(8, 0))

    clear_btn = tk.Button(
        query_row, text="Clear",
        font=("Georgia", 10),
        bg=PANEL, fg=TEXT_DIM,
        activebackground="#1f2937",
        relief="flat", padx=10, pady=4,
        cursor="hand2",
        command=lambda: [
            query_var.set(""),
            results_box.configure(state="normal"),
            results_box.delete("1.0", "end"),
            results_box.configure(state="disabled")
        ]
    )
    clear_btn.pack(side="left", padx=(4, 0))

    # Hint line
    tk.Label(
        input_frame,
        text="Free-text search — documents ranked by cosine similarity (tf·idf weighting)",
        font=("Courier New", 9), bg=BG, fg=TEXT_DIM, anchor="w"
    ).pack(anchor="w", pady=(6, 0))

    # ── Results area ───────────────────────────────────────────────────
    tk.Frame(right, bg=BORDER, height=1).pack(fill="x", padx=20, pady=(4, 0))

    tk.Label(right, text="Results — ranked by cosine similarity",
             font=("Georgia", 10, "bold"), bg=BG, fg=TEXT_DIM,
             anchor="w", padx=20, pady=6).pack(fill="x")

    results_box = scrolledtext.ScrolledText(
        right, font=FONT_MONO,
        bg=PANEL, fg=TEXT,
        insertbackground=ACCENT,
        relief="flat", bd=0,
        padx=16, pady=12,
        state="disabled",
        wrap="word"
    )
    results_box.pack(fill="both", expand=True, padx=20, pady=(0, 16))

    # Text tags
    results_box.tag_configure("label",    foreground=TEXT_DIM,  font=("Georgia", 10, "bold"))
    results_box.tag_configure("query",    foreground=ACCENT2,   font=FONT_MONO)
    results_box.tag_configure("count",    foreground=SUCCESS,   font=("Courier New", 11, "bold"))
    results_box.tag_configure("ids",      foreground=ACCENT,    font=FONT_MONO)
    results_box.tag_configure("header",   foreground=TEXT_DIM,  font=("Courier New", 10, "bold"))
    results_box.tag_configure("docid",    foreground=ACCENT,    font=FONT_MONO)
    results_box.tag_configure("fname",    foreground=TEXT,      font=FONT_MONO)
    results_box.tag_configure("score_hi", foreground=SUCCESS,   font=FONT_MONO)
    results_box.tag_configure("score_md", foreground=WARN,      font=FONT_MONO)
    results_box.tag_configure("score_lo", foreground=TEXT_DIM,  font=FONT_MONO)
    results_box.tag_configure("dim",      foreground=TEXT_DIM,  font=FONT_MONO)
    results_box.tag_configure("error",    foreground="#ff6b6b", font=FONT_MONO)

    # ── Status bar ─────────────────────────────────────────────────────
    status = tk.Frame(root, bg=PANEL, pady=4)
    status.pack(fill="x", side="bottom")
    tk.Label(
        status,
        text="CS4051 — Information Retrieval  •  Vector Space Model  •  Spring 2026",
        font=("Georgia", 9), bg=PANEL, fg=TEXT_DIM
    ).pack()

    root.mainloop()
