# backend/main.py

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import numpy as np
import io

from face_utils import face_system
import config

# ✅ เพิ่ม import สำหรับ liveness/blink + head pose
from liveness_detection import liveness_detector, head_pose_detector
import cv2


# สร้าง FastAPI app
app = FastAPI(
    title="Face Recognition API",
    description="API สำหรับระบบ Face Recognition Login",
    version="1.0.0"
)

# ตั้งค่า CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ===== Helper Functions =====

def read_image(file_content: bytes) -> np.ndarray:
    """แปลงไฟล์เป็น numpy array (RGB)"""
    image = Image.open(io.BytesIO(file_content))
    return np.array(image.convert('RGB'))


# ===== API Endpoints =====

@app.get("/")
async def root():
    """หน้าแรก"""
    return {
        "message": "🎭 Face Recognition API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "detect": "POST /detect",
            "register": "POST /register",
            "verify": "POST /verify",
            "identify": "POST /identify",  # NEW
            "detect_blink": "POST /detect-blink",  # ✅ NEW
            "detect_head_pose": "POST /detect-head-pose",  # ✅ NEW
            "users": "GET /users",
            "delete": "DELETE /user/{user_id}"
        }
    }


@app.get("/health")
async def health_check():
    """ตรวจสอบสถานะ API"""
    return {"status": "healthy", "service": "Face Recognition API"}


@app.post("/detect")
async def detect_face(file: UploadFile = File(...)):
    """ตรวจจับใบหน้าในภาพ"""
    try:
        contents = await file.read()
        image_array = read_image(contents)

        has_face, face_count = face_system.detect_face(image_array)

        return {
            "success": True,
            "has_face": has_face,
            "face_count": face_count,
            "message": f"พบใบหน้า {face_count} คน" if has_face else "ไม่พบใบหน้า"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")


@app.post("/register")
async def register_face(
    user_id: str = Form(..., description="รหัสผู้ใช้"),
    file: UploadFile = File(..., description="รูปภาพใบหน้า")
):
    """ลงทะเบียนใบหน้า"""
    try:
        contents = await file.read()
        image_array = read_image(contents)

        has_face, face_count = face_system.detect_face(image_array)

        if not has_face:
            raise HTTPException(
                status_code=400,
                detail="❌ ไม่พบใบหน้าในภาพ"
            )

        if face_count > 1:
            raise HTTPException(
                status_code=400,
                detail=f"❌ พบใบหน้ามากกว่า 1 คน ({face_count} คน)"
            )

        encoding = face_system.create_encoding(image_array)
        if encoding is None:
            raise HTTPException(
                status_code=400,
                detail="❌ ไม่สามารถประมวลผลใบหน้าได้"
            )

        face_system.save_encoding(user_id, encoding)

        return {
            "success": True,
            "user_id": user_id,
            "message": f"✅ ลงทะเบียนใบหน้าสำหรับ {user_id} สำเร็จ"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")


@app.post("/verify")
async def verify_face(
    user_id: str = Form(..., description="รหัสผู้ใช้"),
    file: UploadFile = File(..., description="รูปภาพใบหน้า")
):
    """ยืนยันใบหน้า"""
    try:
        contents = await file.read()
        image_array = read_image(contents)

        has_face, _ = face_system.detect_face(image_array)
        if not has_face:
            raise HTTPException(
                status_code=400,
                detail="❌ ไม่พบใบหน้าในภาพ"
            )

        is_match, confidence = face_system.verify(image_array, user_id)

        if is_match:
            return {
                "success": True,
                "verified": True,
                "user_id": user_id,
                "confidence": confidence,
                "message": f"✅ ยืนยันตัวตนสำเร็จ (ความมั่นใจ {confidence}%)"
            }
        else:
            return {
                "success": True,
                "verified": False,
                "user_id": user_id,
                "confidence": confidence,
                "message": f"❌ ยืนยันตัวตนไม่สำเร็จ"
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")


# ===== NEW ENDPOINT: Identify (Real-time Login) =====

@app.post("/identify")
async def identify_face(file: UploadFile = File(...)):
    """
    ระบุตัวตนจากใบหน้า (สำหรับ Real-time Login)

    ไม่ต้องส่ง user_id มา ระบบจะค้นหาเองว่าเป็นใคร
    """
    try:
        contents = await file.read()
        image_array = read_image(contents)

        # ตรวจสอบว่ามีใบหน้า
        has_face, face_count = face_system.detect_face(image_array)

        if not has_face:
            return {
                "success": True,
                "identified": False,
                "user_id": None,
                "confidence": 0,
                "message": "ไม่พบใบหน้าในภาพ"
            }

        if face_count > 1:
            return {
                "success": True,
                "identified": False,
                "user_id": None,
                "confidence": 0,
                "message": f"พบใบหน้ามากกว่า 1 คน ({face_count} คน)"
            }

        # ระบุตัวตน
        user_id, confidence, all_matches = face_system.identify(image_array)

        if user_id:
            return {
                "success": True,
                "identified": True,
                "user_id": user_id,
                "confidence": confidence,
                "message": f"✅ ตรวจพบ: {user_id} (ความมั่นใจ {confidence}%)",
                "all_matches": all_matches[:3]  # แสดงแค่ 3 อันดับแรก
            }
        else:
            return {
                "success": True,
                "identified": False,
                "user_id": None,
                "confidence": confidence,
                "message": "ไม่พบผู้ใช้ที่ตรงกัน",
                "all_matches": all_matches[:3]
            }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")


# ===== NEW ENDPOINT: Detect Blink (Liveness) =====

@app.post("/detect-blink")
async def detect_blink(file: UploadFile = File(...)):
    """
    ตรวจจับการกระพริบตา

    Returns:
        - is_blinking: กำลังกระพริบหรือไม่
        - avg_ear: Eye Aspect Ratio เฉลี่ย
        - details: รายละเอียดเพิ่มเติม
    """
    try:
        contents = await file.read()

        # แปลงเป็น numpy array (BGR)
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="ไม่สามารถอ่านภาพได้"
            )

        # ตรวจจับการกระพริบ
        is_blinking, avg_ear, details = liveness_detector.detect_blink(image)

        return {
            "success": True,
            "is_blinking": is_blinking,
            "avg_ear": avg_ear,
            "details": details
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")


# ===== NEW ENDPOINT: Detect Head Pose (Liveness) =====

@app.post("/detect-head-pose")
async def detect_head_pose_endpoint(file: UploadFile = File(...)):
    """
    ตรวจจับการหันหน้า (Head Pose Detection)

    Returns:
        - yaw: มุมซ้าย-ขวา (องศา)
        - pitch: มุมขึ้น-ลง (องศา)
        - roll: มุมเอียง (องศา)
        - direction: 'left', 'right', 'center', 'unknown'
    """
    try:
        # ตรวจสอบว่า head_pose_detector พร้อมใช้งานหรือไม่
        if head_pose_detector is None:
            raise HTTPException(
                status_code=503,
                detail="Head Pose Detection ไม่พร้อมใช้งาน"
            )

        contents = await file.read()

        # แปลงเป็น numpy array (BGR)
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise HTTPException(
                status_code=400,
                detail="ไม่สามารถอ่านภาพได้"
            )

        # ตรวจจับการหันหน้า
        success, pose_info = head_pose_detector.get_head_pose(image)

        return {
            "success": success,
            "pose": pose_info
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in detect_head_pose_endpoint: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"เกิดข้อผิดพลาด: {str(e)}")


@app.get("/users")
async def list_users():
    """แสดงรายชื่อผู้ใช้ทั้งหมด"""
    users = face_system.list_users()
    return {
        "success": True,
        "count": len(users),
        "users": users
    }


@app.delete("/user/{user_id}")
async def delete_user(user_id: str):
    """ลบข้อมูลผู้ใช้"""
    success = face_system.delete_encoding(user_id)

    if success:
        return {
            "success": True,
            "message": f"✅ ลบข้อมูลของ {user_id} สำเร็จ"
        }
    else:
        raise HTTPException(
            status_code=404,
            detail=f"❌ ไม่พบข้อมูลของ {user_id}"
        )


# รัน server
# รัน server
if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Face Recognition API...")
    print("📝 API Docs: http://localhost:8000/docs")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
