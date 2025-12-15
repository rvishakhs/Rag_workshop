from base import open_and_read_pdf
import re
import random
import textwrap

# Import the data
pdf_path = "human-nutrition-text.pdf"
pages_and_texts = open_and_read_pdf(pdf_path)

# Helper to detect "chapter start" pages
def is_chapter_header_page(text:str) -> bool:
    return re.search(r"university\s+of\s+hawai", text, flags=re.IGNORECASE) is not None

def guess_tittle_from_the_page(text:str) -> str:
    """
    Best-Effort chapter tittle guess = the text before the university of hawai header line.
    fall back to the first ~120 characters
    :param text:
    :return:
    """
    m = re.search(r"university\s+of\s+hawai", text, flags=re.IGNORECASE)
    if m:
        tittle = text[:m.start()].strip()
        # keep it readable
        tittle = re.sub(r"\s+", " ", tittle).strip()
        if 10<= len(tittle) <= 180:
            return tittle

    # Fall back
    t = re.sub(r"\s+", " ", text).strip()
    return t[:120] if t else "Untittled Chapter"

# Build Chapter chunks
def chapter_chunk_pdf_pages(pages_and_texts:list[dict]) -> list[dict]:
    if not pages_and_texts:
        return []

    # Find all the page indices that look like the start of a chapter
    chapter_starts = []
    for i, p in enumerate(pages_and_texts):
        text = p["text"]
        if is_chapter_header_page(text):
            chapter_starts.append(i)

    # If nothing detected, return an empty (or treat entire doc as one chunk)
    if not chapter_starts:
        all_text = " ".join(p["text"] for p in pages_and_texts).strip()
        return [{
            "chapter_index": 0,
            "tittle": guess_tittle_from_the_page(all_text),
            "page_start": pages_and_texts[0]["page_number"],
            "page_end": pages_and_texts[-1]["page_number"],
            "chunk_char_count": len(all_text),
            "chunk_word_count": len(all_text.split()),
            "chunk_token_count": round(len(all_text) / 4, 2),
            "chunk_text": all_text
        }]

    # Build chapter ranges (start -> next_start-1)
    chapter_chunks = []
    for ci, s in enumerate(chapter_starts):
        e = (chapter_starts)
