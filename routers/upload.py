from fastapi import APIRouter, UploadFile, File, HTTPException
from services.file_handler import save_upload, prepare_image
from services.ocr import extract_Diabetes_values
from services.predictor import predict_diabetes
from services.ocr import extract_Diabetes_values, generate_clinical_note

router = APIRouter()

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "application/pdf"}


@router.post("/diabetes")
async def upload_diabetes(file: UploadFile = File(...)):

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"نوع الملف مش مدعوم")

    try:
        file_path  = save_upload(file)
        image_path = prepare_image(file_path)
        lab_values = extract_Diabetes_values(image_path)
        result = predict_diabetes(lab_values)
        comment = generate_clinical_note(result.get("diagnosis"), lab_values)

        return {
            "diagnosis":  result.get("diagnosis"),
            "confidence": result.get("confidence"),
            "comment":    comment,
            "values":     lab_values,
            "status":     result.get("status", "success")
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))