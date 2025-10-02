"""PDF Processing Module for extracting and chunking text from PDF documents"""

from typing import List, Dict
from pypdf import PdfReader
import tiktoken
from config import CHUNK_SIZE, CHUNK_OVERLAP


class PDFProcessor:
    """Handles PDF text extraction and intelligent chunking"""

    def __init__(self, chunk_size: int = CHUNK_SIZE, chunk_overlap: int = CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract all text from a PDF file"""
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")

    def chunk_text(self, text: str, metadata: Dict = None) -> List[Dict]:
        """
        Split text into overlapping chunks with metadata

        Args:
            text: The text to chunk
            metadata: Additional metadata to attach to each chunk

        Returns:
            List of dictionaries containing chunk text and metadata
        """
        if not text:
            return []

        # Split by sentences for more natural chunks
        sentences = text.replace('\n', ' ').split('. ')

        chunks = []
        current_chunk = []
        current_length = 0

        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            # Add period back if it was removed
            if not sentence.endswith('.'):
                sentence += '.'

            sentence_tokens = len(self.encoding.encode(sentence))

            # If single sentence exceeds chunk size, split it further
            if sentence_tokens > self.chunk_size:
                if current_chunk:
                    chunks.append({
                        "text": ' '.join(current_chunk),
                        "metadata": metadata or {},
                        "token_count": current_length
                    })
                    current_chunk = []
                    current_length = 0

                # Split long sentence by words
                words = sentence.split()
                temp_chunk = []
                temp_length = 0

                for word in words:
                    word_tokens = len(self.encoding.encode(word))
                    if temp_length + word_tokens > self.chunk_size:
                        chunks.append({
                            "text": ' '.join(temp_chunk),
                            "metadata": metadata or {},
                            "token_count": temp_length
                        })
                        temp_chunk = []
                        temp_length = 0
                    temp_chunk.append(word)
                    temp_length += word_tokens

                if temp_chunk:
                    current_chunk = temp_chunk
                    current_length = temp_length
                continue

            # Check if adding this sentence exceeds chunk size
            if current_length + sentence_tokens > self.chunk_size:
                chunks.append({
                    "text": ' '.join(current_chunk),
                    "metadata": metadata or {},
                    "token_count": current_length
                })

                # Keep last few sentences for overlap
                overlap_chunk = []
                overlap_length = 0
                for s in reversed(current_chunk):
                    s_tokens = len(self.encoding.encode(s))
                    if overlap_length + s_tokens > self.chunk_overlap:
                        break
                    overlap_chunk.insert(0, s)
                    overlap_length += s_tokens

                current_chunk = overlap_chunk
                current_length = overlap_length

            current_chunk.append(sentence)
            current_length += sentence_tokens

        # Add remaining chunk
        if current_chunk:
            chunks.append({
                "text": ' '.join(current_chunk),
                "metadata": metadata or {},
                "token_count": current_length
            })

        return chunks

    def process_pdf(self, pdf_path: str, document_name: str = None) -> List[Dict]:
        """
        Complete pipeline: extract text from PDF and chunk it

        Args:
            pdf_path: Path to the PDF file
            document_name: Optional name for the document

        Returns:
            List of chunks with metadata
        """
        text = self.extract_text_from_pdf(pdf_path)

        metadata = {
            "source": pdf_path,
            "document_name": document_name or pdf_path.split('/')[-1]
        }

        chunks = self.chunk_text(text, metadata)

        # Add chunk index to metadata
        for i, chunk in enumerate(chunks):
            chunk["metadata"]["chunk_index"] = i
            chunk["metadata"]["total_chunks"] = len(chunks)

        return chunks
