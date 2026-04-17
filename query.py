import math
from collections import defaultdict
from preprocessing import preprocess, stem

ALPHA = 0.005


def vsm_query(query_str, tf, df, doc_map, doc_norms, N, stopwords, alpha=ALPHA, top_k=None):
   
    #Process a free-text VSM query and return ranked documents
    #Returns:List of (doc_id, filename, score) tuples sorted by score descending

    #preprocess query
    query_terms = preprocess(query_str, stopwords)

    if not query_terms:
        return []

    #compute query tf 
    query_tf = defaultdict(int)
    for term in query_terms:
        query_tf[term] += 1

    #compute query vector weights and query norm
    query_weights = {}
    query_norm_sq = 0.0
    for term, count in query_tf.items():
        idf = math.log10(N / df[term]) if df.get(term, 0) > 0 else 0.0
        w = count * idf
        query_weights[term] = w
        query_norm_sq += w * w

    query_norm = math.sqrt(query_norm_sq) if query_norm_sq > 0 else 0.0

    if query_norm == 0.0:
        #query terms have zero idf == no results
        return []

    # compute dot product between query and each candidate document
    # for efficency visit docs that match at least one query word
    dot_products = defaultdict(float)
    for term, q_weight in query_weights.items():
        if q_weight == 0.0:
            continue
        # Find all docs that contain this term
        for doc_id in range(N):
            if tf[doc_id].get(term, 0) > 0:
                idf = math.log10(N / df[term])
                d_weight = tf[doc_id][term] * idf
                dot_products[doc_id] += q_weight * d_weight

    # compute cosine similarity complete the formula
    results = []
    for doc_id, dot in dot_products.items():
        d_norm = doc_norms.get(doc_id, 0.0)
        if d_norm == 0.0:
            continue
        score = dot / (query_norm * d_norm)
        if score >= alpha:
            results.append((doc_id, doc_map[doc_id], score))

    # sort by score descending most fimiliar at the top hence faster retrival
    results.sort(key=lambda x: x[2], reverse=True)

    if top_k is not None:
        results = results[:top_k]

    return results


def get_result_ids(query_str, tf, df, doc_map, doc_norms, N, stopwords, alpha=ALPHA):

    results = vsm_query(query_str, tf, df, doc_map, doc_norms, N, stopwords, alpha)
    return {str(doc_id) for doc_id, _, _ in results}
