
from pathlib import Path

import pymupdf
from fastapi import HTTPException, UploadFile


ALLOWED_EXTENSIONS = {".pdf", ".txt"}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def validate_file(file: UploadFile) -> None:
    """
    Validate the uploaded file.
    """

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="File name is required"
        )

    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                "Unsupported file type. "
                "Only PDF and TXT are allowed."
            )
        )


async def extract_text(file: UploadFile) -> str:
    """
    Extract text from PDF or TXT file.
    """

    extension = Path(file.filename).suffix.lower()

    # =====================================================
    # READ FILE
    # =====================================================

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    # =====================================================
    # CHECK FILE SIZE
    # =====================================================

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the 10 MB limit"
        )

    # =====================================================
    # TXT FILE
    # =====================================================

    if extension == ".txt":

        text = content.decode(
            "utf-8",
            errors="ignore"
        )

    # =====================================================
    # PDF FILE
    # =====================================================

    elif extension == ".pdf":

        try:
            pdf = pymupdf.open(
                stream=content,
                filetype="pdf"
            )

            pages = []

            for page in pdf:
                page_text = page.get_text()

                if page_text:
                    pages.append(page_text)

            pdf.close()

            text = "\n".join(pages)

        except Exception as exc:
            raise HTTPException(
                status_code=400,
                detail=f"Unable to read PDF file: {exc}"
            )

    # =====================================================
    # UNSUPPORTED FILE
    # =====================================================

    else:

        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    # =====================================================
    # CLEAN TEXT
    # =====================================================

    text = text.strip()

    # =====================================================
    # CHECK EXTRACTED TEXT
    # =====================================================

    if not text:
        raise HTTPException(
            status_code=400,
            detail="No text could be extracted from the document"
        )

    return text

