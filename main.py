from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import SessionLocal, WasteLog, User
from PIL import Image
import torch
import torch.nn as nn
from torchvision import models, transforms
import io
import os
import uuid

app = FastAPI(title="The Phantoms - WasteNet API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- NEW: File Storage System ---
# Create an uploads folder if it doesn't exist to store user images
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Mount the folder so the frontend can access images via URL (e.g., /uploads/image123.jpg)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# --- 1. AI Model & Image Processing Pipeline ---
DEVICE = torch.device("cpu") 
NUM_CLASSES = 3
CLASSES = ['Biodegradable', 'Hazardous', 'Recyclable']

model = models.efficientnet_b3(weights=None)
num_ftrs = model.classifier[1].in_features
model.classifier[1] = nn.Linear(num_ftrs, NUM_CLASSES)

try:
    model.load_state_dict(torch.load("best_waste_model.pt", map_location=DEVICE))
    model.eval()
    print("✅ AI Model loaded successfully!")
except FileNotFoundError:
    print("❌ WARNING: 'best_waste_model.pt' not found in this folder.")

# The Image Processing Pipeline (Resizing and Normalizing)
transform = transforms.Compose([
    transforms.Resize((320, 320)),
    transforms.CenterCrop(300),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# --- 2. Reward & Carbon Logic ---
CARBON_FACTORS = {"Biodegradable": 0.8, "Recyclable": 2.5, "Hazardous": 5.0}
POINTS_SYSTEM = {"Biodegradable": 10, "Recyclable": 20, "Hazardous": 50}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- 3. API Endpoints ---

# Quick mock endpoint to create a user for testing
@app.post("/api/v1/auth/signup")
def login_or_signup(username: str = Form(...), email: str = Form(...), db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == username).first()
    
    if existing_user:
        # Calculate this specific user's historical stats
        personal_items = db.query(WasteLog).filter(WasteLog.user_id == existing_user.id).count()
        personal_carbon = db.query(func.sum(WasteLog.carbon_saved_kg)).filter(WasteLog.user_id == existing_user.id).scalar()
        personal_carbon = float(personal_carbon) if personal_carbon else 0.0
        
        return {
            "user_id": existing_user.id, 
            "message": "Login successful",
            "total_eco_points": existing_user.total_eco_points,
            "personal_items": personal_items,
            "personal_carbon": round(personal_carbon, 2)
        }
    
    # If brand new user, everything starts at 0
    db_user = User(username=username, email=email, hashed_password="hashed_dummy_password", total_eco_points=0)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return {
        "user_id": db_user.id, 
        "message": "User created successfully",
        "total_eco_points": db_user.total_eco_points,
        "personal_items": 0,
        "personal_carbon": 0.0
    }
@app.post("/api/v1/predict")
async def predict_waste(user_id: int = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):



    # Verify user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # --- FILE STORAGE ---
    # Generate a unique filename so uploads don't overwrite each other
    file_extension = file.filename.split(".")[-1]
    unique_filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)

    # Save the physical file to the local hard drive
    image_bytes = await file.read()
    with open(file_path, "wb") as f:
        f.write(image_bytes)

    # --- IMAGE PIPELINE & INFERENCE ---
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    input_tensor = transform(image).unsqueeze(0).to(DEVICE)
    
    with torch.no_grad():
        outputs = model(input_tensor)
        probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
        confidence, predicted_idx = torch.max(probabilities, 0)
        
    predicted_class = CLASSES[predicted_idx.item()]
    conf_score = confidence.item()

    # --- REWARDS & CARBON ---
    weight_kg = 0.5 
    carbon_saved = float(weight_kg * CARBON_FACTORS[predicted_class])
    points_earned = POINTS_SYSTEM[predicted_class]

    # Update Global User Points
    user.total_eco_points += points_earned

    # Save specific scan log
    db_log = WasteLog(
        user_id=user.id,
        image_filepath=f"/uploads/{unique_filename}", # Save the URL path for the frontend
        predicted_class=predicted_class,
        confidence=conf_score,
        estimated_weight_kg=weight_kg,
        carbon_saved_kg=carbon_saved,
        points_awarded=points_earned
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)

    return {
        "status": "success",
        "prediction": predicted_class,
        "confidence": round(conf_score, 4),
        "carbon_saved_kg": round(carbon_saved, 2),
        "points_earned": points_earned,
        "new_total_points": user.total_eco_points,
        "image_url": f"/uploads/{unique_filename}"
    }

@app.get("/api/v1/analytics")
def get_global_analytics(db: Session = Depends(get_db)):
    total_items = db.query(WasteLog).count()
    
    total_carbon = db.query(func.sum(WasteLog.carbon_saved_kg)).scalar()
    total_carbon = float(total_carbon) if total_carbon else 0.0
    
    return {
        "total_items_scanned": total_items,
        "total_co2_saved_kg": round(total_carbon, 2)
    }