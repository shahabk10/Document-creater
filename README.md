# 🎓 QuickAssign Ultimate - AI SaaS for Students

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31-FF4B4B)
![Supabase](https://img.shields.io/badge/Supabase-Auth%20%26%20DB-3ECF8E)
![Gemini AI](https://img.shields.io/badge/Google-Gemini%20Pro-4285F4)

**QuickAssign Ultimate** is a fully functional **SaaS (Software as a Service)** platform designed to help students generate high-quality assignments, humanize AI text, and prepare for exams using quizzes. It features a complete **Authentication System**, **Credit-Based Economy**, and **Payment Integration**.

---

## 🚀 Features

### 🔹 For Students (Core Features)
* **📝 Assignment Writer:** Generates structured essays with Introduction, Headings, and References. (Export to `.docx` & `.pdf`).
* **🤖 AI Humanizer:** Rewrites robotic AI text into natural, human-like language to bypass AI detection.
* **❓ Quiz Generator:** Creates custom MCQs with Answer Keys for exam preparation (Downloadable `.txt`).

### 🔹 SaaS & Business Features
* **🔐 Secure Authentication:** Email Sign Up/Login with **Email Verification** (powered by Supabase).
* **⚡ Credit System:** Users get 5 free credits on sign-up. Each action costs 1 credit.
* **💳 Payment Integration:** Manual WhatsApp-based payment gateway (JazzCash/EasyPaisa/Bank Transfer) to top-up credits.
* **🎨 Ultra-Modern UI:** Dark Mode, Glassmorphism effects, and Lottie Animations.

---

## 🛠️ Tech Stack

* **Frontend:** [Streamlit](https://streamlit.io/) (Python)
* **Backend/DB:** [Supabase](https://supabase.com/) (PostgreSQL + Auth)
* **AI Model:** Google Gemini Flash 1.5
* **Document Handling:** `python-docx` (Word), `fpdf` (PDF)

---

## ⚙️ Installation & Setup

Follow these steps to run the project locally on your machine.

### 1. Clone the Repository
```bash
git clone [https://github.com/shahabk10/quickassign-saas.git](https://github.com/shahabk10/quickassign-saas.git)
cd quickassign-saas
