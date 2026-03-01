# 🌍 EcoIntel-Vision 🌿
**AI-Powered Waste Classification & Real-time Carbon Tracking Dashboard**

[![Next.js](https://img.shields.io/badge/Frontend-Next.js%2014-black?style=flat-square&logo=next.js)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![PyTorch](https://img.shields.io/badge/AI-PyTorch-EE4C2C?style=flat-square&logo=pytorch)](https://pytorch.org/)
[![SQLite](https://img.shields.io/badge/Database-SQLite-003B57?style=flat-square&logo=sqlite)](https://sqlite.org/)

EcoIntel-Vision is an intelligent waste management platform that uses **Deep Learning** to instantly identify recyclable, biodegradable, and hazardous materials. It gamifies the recycling process by rewarding users with **Eco-Points** and tracking their personal contribution to CO2 reduction.

---

## 🚀 Key Features

* **Real-time AI Analysis:** Uses a Custom PyTorch Image Classification model (ResNet architecture) to categorize waste into 6 classes (Plastic, Paper, Glass, Metal, Organic, E-waste).
* **Carbon Offset Calculator:** Automatically calculates KG of CO2 saved based on the material type and weight.
* **Persistent User Profiles:** Smart "Auth-less" login system that remembers your points and history across sessions.
* **Hazardous Waste Alerts:** Specific UI triggers for E-waste to prevent landfill contamination.
* **Dynamic Dashboard:** Built with Next.js, featuring glowing "Electric Borders" and animated progress tracking.

---

## 🛠️ Tech Stack

### **Frontend**
* **Next.js 14:** For a lightning-fast React-based dashboard.
* **Tailwind CSS:** For modern, responsive styling.
* **Framer Motion:** For fluid UI animations and transitions.

### **Backend (Python)**
* **FastAPI:** High-performance asynchronous API framework.
* **SQLAlchemy:** ORM for managing the SQLite database.
* **Uvicorn:** ASGI server for low-latency AI inference.

### **AI / Machine Learning**
* **PyTorch:** Loading and running the `.pt` model weights.
* **Torchvision:** Image preprocessing and transformations.

---

## 📊 How It Works

1.  **Input:** User uploads an image of waste (e.g., a plastic bottle).
2.  **Processing:** The FastAPI backend receives the image, converts it to a tensor, and runs it through the trained Neural Network.
3.  **Logic:** The system applies **EPA-based Carbon Factors** to determine environmental impact.
4.  **Storage:** Data is logged in the SQLite DB under the user's unique ID.
5.  **Output:** The frontend updates instantly, showing the classification, carbon saved, and earned Eco-Points.

---

## 🔧 Installation & Setup

### 1. Backend Setup
```bash
cd ecointel-vision
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn main:app --reload
