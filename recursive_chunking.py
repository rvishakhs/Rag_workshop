from tqdm.auto import tqdm
from base import open_and_read_pdf
import nltk
# nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

# Import the data
pdf_path = "human-nutrition-text.pdf"
pages_and_texts = open_and_read_pdf(pdf_path)

def recursive_chunking(text: str, max_chunk_size: int = 1000, min_chunk_size: int = 100 ) -> list:
    """
    Takes PDF pages with text and splits them into chunks.
    :param text:
    :param max_chunk_size:
    :param min_chunk_size:
    :return: Return a list of chunks.
    """
    def split_chunk(chunk: str) -> list:
        if len(chunk) <= max_chunk_size:
            return [chunk]

        # Try splitting by double newlines
        sections = chunk.split("\n\n")
        if len(sections) > 1:
            results = []
            for section in sections:
                if section.strip():
                    results.extend(split_chunk(section.strip()))
            return results
        # Try splitting by single newlines
        sections = chunk.split("\n")
        if len(sections) > 1:
            results = []
            for section in sections:
                if section.strip():
                    results.extend(split_chunk(section.strip()))
            return results

        # Try splitting by sentences
        sentences = nltk.sent_tokenize(chunk)
        chunks, current_chunk, current_size = [], [], 0
        for sentence in sentences:
            if current_size + len(sentence) > max_chunk_size:
                if current_chunk:
                    chunks.append(" ".join(current_chunk))
                current_chunk = [sentence]
                current_size = len(sentence)
            else:
                current_chunk.append(sentence)
                current_size += len(sentence)

        if current_chunk:
            chunks.append(" ".join(current_chunk))
        return chunks

    return split_chunk(text)

def recursive_chunk_pdf_pages(pages_and_texts: list, max_chunk_size: int = 1000, min_chunk_size: int = 100 ) -> list[dict]:
    """
    Takes PDF pages with text and splits them into chunks.
    :param oages_and_texts:
    :param max_chunk_size:
    :param min_chunk_size:
    :return:
    """
    all_chunks = []
    for page in tqdm(pages_and_texts, desc="Chunking"):
        page_number = page["page_number"]
        page_text = page["text"]

        chunks = recursive_chunking(page_text, max_chunk_size, min_chunk_size)

        for i, chunk in enumerate(chunks):
            all_chunks.append({
                "page_number": page_number,
                "chunk_index": i,
                "chunk_char_count": len(chunk),
                "chunk_word_count": len(chunk.split()),
                "chunk_token_count": len(chunk) / 4,
                "chunk_text": chunk,
            })

    return all_chunks

chunked_pages = recursive_chunk_pdf_pages(pages_and_texts, max_chunk_size=1000, min_chunk_size=100)
print(f"chunked pages and length: {len(chunked_pages)}")




