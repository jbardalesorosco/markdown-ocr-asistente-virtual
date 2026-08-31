import os
import io
import tempfile
import traceback
import pymupdf
import pymupdf4llm
from PIL import Image
from rapidocr_onnxruntime import RapidOCR
from fastapi import FastAPI, UploadFile, File, HTTPException
from docx import Document

app = FastAPI(title="Document to Markdown OCR Engine")
ocr_engine = RapidOCR()

def process_scanned_pdf(doc: pymupdf.Document) -> str:
    markdown_pages = []

    for page_idx in range(len(doc)):
        page = doc[page_idx]
        # Renderizar la página a imagen (DPI 300 para alta fidelidad de OCR)
        pix = page.get_pixmap(dpi=300)
        img_bytes = pix.tobytes("png")
        img = Image.open(io.BytesIO(img_bytes))

        # Ejecutar reconocimiento OCR
        result, _ = ocr_engine(img)

        if result:
            page_lines = []
            for item in result:
                text = item[1].strip()
                if not text:
                    continue

                # Heurísticas de formato para resoluciones y encabezados legales
                if text.isupper() and len(text) < 60 and not text.isdigit():
                    page_lines.append(f"## {text}\n")
                elif text.startswith("Artículo") or text.startswith("Articulo") or text.startswith("SE RESUELVE"):
                    page_lines.append(f"### {text}\n")
                else:
                    page_lines.append(f"{text}\n")

            markdown_pages.append("\n".join(page_lines))
        else:
            markdown_pages.append("")

    return "\n\n---\n\n".join(markdown_pages)

def docx_to_markdown(file_path: str) -> str:
    doc = Document(file_path)
    lines = []
    for p in doc.paragraphs:
        text = p.text.strip()
        if not text:
            continue
        style = p.style.name.lower() if p.style else ""
        if "heading 1" in style or "título 1" in style:
            lines.append(f"# {text}\n")
        elif "heading 2" in style or "título 2" in style:
            lines.append(f"## {text}\n")
        elif "heading 3" in style or "título 3" in style:
            lines.append(f"### {text}\n")
        else:
            lines.append(f"{text}\n")
    return "\n".join(lines)

@app.post("/convert")
async def convert_document(file: UploadFile = File(...)):
    filename = file.filename if file.filename else "temp_doc"
    suffix = os.path.splitext(filename)[1].lower()

    # Crear archivo temporal con cierre explícito para Windows
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    temp_path = temp_file.name
    try:
        content = await file.read()
        temp_file.write(content)
        temp_file.close()

        if suffix == ".docx":
            markdown_text = docx_to_markdown(temp_path)
        else:
            # 1. Intentar extracción directa a Markdown
            raw_markdown = pymupdf4llm.to_markdown(temp_path).strip()

            # Limpiar caracteres separadores para validar si realmente contenía texto
            clean_text = raw_markdown.replace("-", "").replace("\n", "").strip()

            # 2. Si no tiene capa de texto (PDF escaneado), procesar con OCR visual
            if len(clean_text) < 20:
                with pymupdf.open(temp_path) as pdf_doc:
                    markdown_text = process_scanned_pdf(pdf_doc)
            else:
                markdown_text = raw_markdown

        return {"markdown": markdown_text}

    except Exception as e:
        print("--- ERROR EN PYTHON ---")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)