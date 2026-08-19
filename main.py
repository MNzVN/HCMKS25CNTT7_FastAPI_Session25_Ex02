from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import JSONResponse


# ==================================================
# 1. KHỞI TẠO FASTAPI
# ==================================================

app = FastAPI(
    title="Learning Document Upload API",
    description="API upload tài liệu học tập"
)


# ==================================================
# 2. CẤU HÌNH THƯ MỤC LƯU FILE
# ==================================================

UPLOAD_FOLDER = Path("storage/documents")

# Tự động tạo thư mục nếu chưa tồn tại
UPLOAD_FOLDER.mkdir(
    parents=True,
    exist_ok=True
)


# ==================================================
# 3. DANH SÁCH LOẠI TÀI LIỆU ĐƯỢC PHÉP
# ==================================================

ALLOWED_DOCUMENT_TYPES = [
    "lecture",
    "assignment",
    "reference"
]


# ==================================================
# 4. DANH SÁCH ĐỊNH DẠNG FILE ĐƯỢC PHÉP
# ==================================================

ALLOWED_EXTENSIONS = [
    ".pdf",
    ".doc",
    ".docx",
    ".ppt",
    ".pptx"
]


# ==================================================
# 5. KÍCH THƯỚC FILE TỐI ĐA
# ==================================================

MAX_FILE_SIZE = 10 * 1024 * 1024


# ==================================================
# 6. API UPLOAD DOCUMENT
# ==================================================

@app.post("/documents")
async def upload_document(
    title: str = Form(...),
    course_code: str = Form(...),
    document_type: str = Form(...),
    description: str = Form(""),
    document: UploadFile = File(...),
):

    # ==================================================
    # BƯỚC 1: KIỂM TRA TÊN TÀI LIỆU
    # ==================================================

    title = title.strip()

    if not title:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Document title is required"
            }
        )


    # ==================================================
    # BƯỚC 2: CHUẨN HÓA MÃ MÔN HỌC
    # ==================================================

    course_code = course_code.strip().upper()

    if not course_code:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Course code is required"
            }
        )


    # ==================================================
    # BƯỚC 3: KIỂM TRA DOCUMENT TYPE
    # ==================================================

    document_type = document_type.strip().lower()

    if document_type not in ALLOWED_DOCUMENT_TYPES:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "Document type is not allowed"
            }
        )


    # ==================================================
    # BƯỚC 4: KIỂM TRA FILENAME
    # ==================================================

    original_filename = document.filename

    if not original_filename:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "File is required"
            }
        )


    # ==================================================
    # BƯỚC 5: LẤY PHẦN MỞ RỘNG BẰNG Path.suffix
    # ==================================================

    extension = Path(original_filename).suffix.lower()


    # ==================================================
    # BƯỚC 6: KIỂM TRA ĐỊNH DẠNG FILE
    # ==================================================

    if extension not in ALLOWED_EXTENSIONS:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "File type is not allowed"
            }
        )


    # ==================================================
    # BƯỚC 7: ĐỌC FILE
    # ==================================================

    content = await document.read()


    # ==================================================
    # BƯỚC 8: KIỂM TRA FILE RỖNG
    # ==================================================

    if len(content) == 0:
        return JSONResponse(
            status_code=400,
            content={
                "success": False,
                "message": "File cannot be empty"
            }
        )


    # ==================================================
    # BƯỚC 9: KIỂM TRA KÍCH THƯỚC FILE
    # ==================================================

    if len(content) > MAX_FILE_SIZE:
        return JSONResponse(
            status_code=413,
            content={
                "success": False,
                "message": "File size must not exceed 10 MB"
            }
        )


    # ==================================================
    # BƯỚC 10: TẠO TÊN FILE MỚI BẰNG UUID
    # ==================================================

    stored_filename = f"{uuid4()}{extension}"


    # ==================================================
    # BƯỚC 11: TẠO ĐƯỜNG DẪN LƯU FILE
    # ==================================================

    file_path = UPLOAD_FOLDER / stored_filename


    # ==================================================
    # BƯỚC 12: LƯU FILE
    # ==================================================

    with open(file_path, "wb") as output_file:
        output_file.write(content)


    # ==================================================
    # BƯỚC 13: TRẢ VỀ KẾT QUẢ
    # ==================================================

    return {
        "success": True,
        "message": "Document uploaded successfully",
        "data": {
            "title": title,
            "course_code": course_code,
            "document_type": document_type,
            "description": description.strip(),

            # Tên file người dùng upload
            "original_filename": original_filename,

            # Tên file được lưu trên server
            "stored_filename": stored_filename,

            # Đường dẫn file
            "file_path": str(file_path)
        }
    }


# ==================================================
# 7. API KIỂM TRA SERVER
# ==================================================

@app.get("/")
def root():

    return {
        "message": "Learning Document Upload API is running"
    }