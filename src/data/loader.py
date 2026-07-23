"""Loads the knowledge base and FAQ CSVs used by the search_knowledge_base tool."""
from pathlib import Path

import pandas as pd

from src.utils.config import get_settings


def load_knowledge_base() -> pd.DataFrame:
    path = Path(get_settings().knowledge_base_path)
    if not path.exists():
        return pd.DataFrame(columns=["Document_ID", "Title", "Content"])
    return pd.read_csv(path)


def load_faq() -> pd.DataFrame:
    path = Path(get_settings().faq_path)
    if not path.exists():
        return pd.DataFrame(columns=["Question", "Answer"])
    return pd.read_csv(path)


def search_documents(query: str, top_k: int = 3) -> list[dict]:
    """Naive keyword-overlap search across the knowledge base + FAQ (no vector DB in this project)."""
    query_words = {w.lower() for w in query.split() if len(w) > 2}
    results: list[dict] = []

    kb = load_knowledge_base()
    for _, row in kb.iterrows():
        text = f"{row['Title']} {row['Content']}".lower()
        score = sum(1 for w in query_words if w in text)
        if score > 0:
            results.append(
                {
                    "source": row["Title"],
                    "content": row["Content"],
                    "score": score,
                }
            )

    faq = load_faq()
    for _, row in faq.iterrows():
        text = f"{row['Question']} {row['Answer']}".lower()
        score = sum(1 for w in query_words if w in text)
        if score > 0:
            results.append(
                {
                    "source": row["Question"],
                    "content": row["Answer"],
                    "score": score,
                }
            )

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:top_k]
