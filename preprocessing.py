import re
import os

#stored stopwrods for 0(1) retrival if file fails
BUILTIN_STOPWORDS = {
    "a", "is", "the", "of", "all", "and", "to", "can", "be", "as",
    "once", "for", "at", "am", "are", "has", "have", "had", "up",
    "his", "her", "in", "on", "no", "we", "do"
}

#load stopwords from file line by line
def load_stopwords(filepath="Stopword-List.txt"):
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            words = set(line.strip().lower() for line in f if line.strip())
        print(f"[Preprocessing] Loaded {len(words)} stopwords from '{filepath}'")
        return words
    print(f"[Preprocessing] '{filepath}' not found — using built-in stopwords.")
    return BUILTIN_STOPWORDS


def stem(word):

    # Strips longest matching suffix first to avoid over-stripping. min lenght =3
    suffixes = ["tion", "ness", "ment", "ing", "ed", "er", "es", "ly", "s"]
    for suffix in suffixes:
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def preprocess(text, stopwords):
    #lowercase
    text = text.lower()

    #create token withon numbers or any charachters use of regular expression done here
    tokens = re.findall(r"[a-zA-Z]+", text)

    processed = []
    for token in tokens:
        if token not in stopwords:
            processed.append(stem(token))
    return processed
