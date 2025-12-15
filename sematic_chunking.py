from base import open_and_read_pdf
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from tqdm import tqdm
import numpy as np
import nltk
nltk.download('punkt', quiet=True)

# Import the data
pdf_path = "human-nutrition-text.pdf"
pages_and_texts = open_and_read_pdf(pdf_path)

# 1. Load a pretrained Sentence Transformer model
model = SentenceTransformer("all-MiniLM-L6-v2")

def sematic_chunking(text: str, similarity_thrrshold: float = 0.8, max_tokens: int = 500) -> list:
    """
    Splits text into sentences based on similarity threshold and max token length.
    :param text: Text to be split
    :param similarity_thrrshold: similarity of tokens to be considered
    :param max_tokens: maximum number of tokens to be considered
    :return: lsit of sentences
    """

    sentences = nltk.sent_tokenize(text)
    if not sentences:
        return []
    embeddings = model.encode(sentences)

    chunks = []
    current_chunk = [sentences[0]]
    current_embedding = embeddings[0]

    for i in range(1, len(sentences)):
        sim = cosine_similarity([current_embedding], [embeddings[i]])[0][0]
        chunk_token_count = len(" ".join(current_chunk)) // 4
        if sim >= similarity_thrrshold and chunk_token_count < max_tokens:
            current_chunk.append(sentences[i])
            current_embedding = np.mean([current_embedding, embeddings[i]], axis=0)
        else:
            chunks.append(" ".join(current_chunk))
            current_chunk = [sentences[i]]
            current_embedding = embeddings[i]
    if current_chunk:
        chunks.append(" ".join(current_chunk))
    return chunks


def semantic_chunking_pdf_pages(pages_and_texts: list, similarity_thrrshold: float = 0.8, max_tokens: int = 500) -> list[dict]:
    """
    Takes Pdf Pages with text and splits them in chunks.
    :param pages_and_texts:
    :param similarity_thrrshold:
    :param max_tokens:
    :return: Lists of dicts with page_number, chunk_index, and chunk text
    """

    all_chunks = []
    for page in tqdm(pages_and_texts):
        page_number = page["page_number"]
        page_text = page["text"]

        chunks = sematic_chunking(page_text, similarity_thrrshold, max_tokens)

        for i, chunk in chunks:
            all_chunks.append({
                "page_number": page_number,
                "chunk_index": i,
                "chunk_char_count": len(chunk),
                "chunk_word_count": len(chunk.split()),
                "chunk_token_count": len(chunk) / 4,
                "chunk_text": chunk,
            })

    return all_chunks

chunked_pages = semantic_chunking_pdf_pages(pages_and_texts, chunk_size=500)
print(f"chunked pages and length: {len(chunked_pages)}")