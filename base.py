import os
import requests
import random

######### Downloading the data ############
# Get pdf document
pdf_path = "human-nutrition-text.pdf"

# Download the path if it's not exist
if not os.path.exists(pdf_path):
    print("PDF not found, downloading...")

    # Url you want to download the paper or PDF file
    url = "https://www.zambiancu.org/1zRead/RevillaMarie%20Kainoa-Human-Nutrition-2020.pdf"

    # The local file name to save the file
    file_name = pdf_path

    # Download the files using requests
    response = requests.get(url)

    # Check if the response is successfull
    if response.status_code == 200:
        with open(file_name, "wb") as f:
            f.write(response.content)
        print(f"The document has been saved to {file_name}")
    else:
        print(f"Failed to download the requested file {response.status_code}")
else:
    print(f"PDF file already exists {pdf_path}")



############# Reading and Cleaning The Data #################
import fitz
from tqdm.auto import tqdm

def text_formatter(text: str) -> str:
    """Performing minor formatting on text"""
    cleaned_text = text.replace("\n", " ").strip()
    return cleaned_text

def open_and_read_pdf(pdf_path: str) -> list[dict]:
    """
    Opens a pdf file and read through page by page and collects the stats

    :param pdf_path: The file path to the PDF
    :return: A list of dictionaries containing the stats eg: Page Number, Word Count, Senetence Count, token_count and extracted text of each page
    """

    doc = fitz.open(pdf_path)
    pages_and_texts = []
    for page_number, page in tqdm(enumerate(doc)): # Iterate through the pages
        text = page.get_text() # Get plain text encoded as UTF-8
        text = text_formatter(text)
        pages_and_texts.append({
            "page_number": page_number,
            "page_word_count": len(text),
            "page_sentence_count": len(text.split(" ")),
            "page_sentence_raw_count": len(text.split(". ")),
            "page_token_count": len(text) / 4, # 1 token = approximately 4 chars
            "text": text
        })
    return pages_and_texts

pages_and_texts = open_and_read_pdf(pdf_path)

######### Analysing Stats about the Docs ###############
import pandas as pd
from tabulate import tabulate  # This is for making the table looks better

df = pd.DataFrame(pages_and_texts)
print(tabulate(df.describe().round(2), headers="keys", tablefmt="psql"))

