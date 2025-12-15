from base import open_and_read_pdf

# Import the data
pdf_path = "human-nutrition-text.pdf"
pages_and_texts = open_and_read_pdf(pdf_path)

def chunk_text(text: str, chunk_size: int) -> list:
    """
    Splits text into chunks of given size.
    :param text: text to split
    :param chunk_size: chunk size
    :return: list of chunks
    """

    chunks = []
    current_chunk = ''
    words = text.split()
    for word in words:
        # Check if adding the word exceeds the chunk size
        if len(current_chunk) + len(word) + 1 <= chunk_size:
            current_chunk += (word + ' ')
        else:
            chunks.append(current_chunk.strip())
            current_chunk = word + ' '

    # Add the last chunk if not empty
    if current_chunk:
        chunks.append(current_chunk.strip())

    return chunks

def chunk_pdf_pages(pages_and_texts: list, chunk_size: int = 500) -> list[dict]:
    """
    Takes Pdf Pages with text and splits them in chunks.
    :param pages_and_texts: pages and texts to split
    :param chunk_size: Chunk size
    :return: List of dicts with page_number, chunk_index, chunk_text
    """
    all_chunks = []

    for page in pages_and_texts:
        page_number = page['page_number']
        page_text = page['text']

        chunks = chunk_text(page_text, chunk_size)
        for i, chunk in enumerate(chunks):
            all_chunks.append({
                'page_number': page_number,
                'chunk_index': i,
                "chunk_char_count": len(chunk),
                "chunk_word_count" : len(chunk.split()),
                "chunk_token_count": len(chunk) / 4,
                "chunk_text": chunk,
            })

    return all_chunks


chunked_pages = chunk_pdf_pages(pages_and_texts, chunk_size=500)
print(f"chunked pages and length: {len(chunked_pages)}")


