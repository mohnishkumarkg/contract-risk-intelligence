from pathlib import Path
import pymupdf

from docx import Document
def is_empty_file(file):
    return file.stat().st_size==0

def pdf_validation(file_path):
    try:
        doc=pymupdf.open(file_path)
        doc.close()
        return True
    except Exception:
        return False

def validate_docx(file):
    try:
        doc=Document(file)
        return True
    except:
        return False
def discover_documents(directory):
    directory = Path(directory)

    accepted = []
    rejected=[]
    if not directory.exists():
        raise FileNotFoundError(f"Directory does not exist: {directory}")

    if not directory.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {directory}")


    for file in directory.iterdir():
        if file.is_file() and file.suffix.lower() in [".pdf", ".docx"] :
            if is_empty_file(file):
                print(f"rejected empty file :{file.name}")
                rejected.append(file)
            elif file.suffix.lower() == ".pdf" and not pdf_validation(file):
                print(f"Corrupted PDF: {file.name}")
                rejected.append(file)

            elif file.suffix.lower() == ".docx" and not validate_docx(file):
                print(f"Corrupted DOCX: {file.name}")
                rejected.append(file)
            else:
                accepted.append(file)
    return accepted,rejected
