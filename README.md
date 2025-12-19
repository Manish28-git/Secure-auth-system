# 🔐 Secure Authentication System (FastAPI + React)

A production-ready authentication system built with FastAPI (backend) and React (frontend) featuring JWT authentication, refresh tokens, and TOTP-based Multi-Factor Authentication (MFA) using Google Authenticator.

This project demonstrates real-world authentication and security patterns used in modern web applications.

---

## ✨ Features

### 🔑 Authentication
- User signup & login
- Secure password hashing
- JWT access token + refresh token
- Token-based API authentication

### 🔐 Multi-Factor Authentication (MFA)
- TOTP-based MFA (Google Authenticator)
- QR code enrollment
- OTP verification
- MFA-aware login flow
- Conditional OTP prompt only when MFA is enabled

### 🧠 Security & UX
- Protected frontend routes
- Auth guards (public & private routes)
- Trusted device support (optional)
- Secure token storage
- Backend security event logging

### 🎨 Frontend
- React (CRA)
- Axios with auth interceptor
- Glassmorphism UI
- Clean, minimal, responsive design

---

## 🏗 Tech Stack

### Backend
- FastAPI
- SQLAlchemy
- JWT (access & refresh tokens)
- pyotp (TOTP)
- SQLite (development) / PostgreSQL (production-ready)

### Frontend
- React
- React Router
- Axios
- CSS (Glassmorphism)

---

## 📁 Project Structure

secure-auth-fastapi/
│
├── app/                     # FastAPI backend
│   ├── api/                 # Auth & MFA routes
│   ├── core/                # Security, JWT utilities
│   ├── db/                  # Models & DB session
│   └── main.py              # FastAPI entry point
│
├── tests/                   # Backend tests
├── secure-auth-frontend/    # React frontend
│   ├── src/
│   │   ├── pages/           # Login, Signup, MFA, Dashboard
│   │   ├── components/      # ProtectedRoute, PublicRoute
│   │   ├── services/        # Axios API config
│   │   └── styles/          # Glassmorphism CSS
│   └── package.json
│
├── requirements.txt
├── .gitignore
└── README.md

---

## 🔄 Authentication Flow

### Normal Login (MFA Disabled)
Signup → Login → JWT Issued → Dashboard

### MFA Enabled Login
Login → MFA Required → OTP Verify → JWT Issued → Dashboard

---

## 🧪 How to Run Locally

### 1️⃣ Backend Setup

cd secure-auth-fastapi
python -m venv env
env\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload

Open Swagger UI:
http://127.0.0.1:8000/docs

---

### 2️⃣ Frontend Setup

cd secure-auth-frontend
npm install
npm start

Open:
http://localhost:3000

---

## 🧪 End-to-End Testing Guide

### ✅ Signup
- Go to /signup
- Create a new account

### ✅ Login (MFA OFF)
- Login with credentials
- Redirected to dashboard
- Access & refresh tokens stored

### ✅ Enable MFA
- From dashboard, click "Enable MFA"
- Scan QR code using Google Authenticator
- Enter OTP and verify
- MFA gets enabled for the account

### ✅ Login (MFA ON)
- Login with email & password
- Redirected to MFA verification screen
- Enter OTP
- Redirected to dashboard

### ✅ Protected Routes
- /dashboard is blocked without login
- /login is blocked when already authenticated
- Logout clears tokens and redirects to login

---

## 🔐 Security Considerations

- Passwords are never stored in plain text
- Access tokens are short-lived
- Refresh tokens supported
- TOTP-based MFA (RFC 6238)
- Token-protected backend APIs
- Frontend route guards for security
---

👤 Author

Manish Kumar Choudhary
Backend / Python Developer
