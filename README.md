# 🗂 Advanced User Management System

A full-featured desktop application built with **Python (Tkinter)** and **MongoDB**.

---

## 📁 Project Structure

```
user_management/
├── app.py           ← Main GUI application (run this)
├── database.py      ← MongoDB data layer (CRUD operations)
├── requirements.txt ← Python dependencies
└── README.md
```

---

## ⚙️ Prerequisites

| Tool | Version | Download |
|------|---------|----------|
| Python | 3.8 + | https://python.org |
| MongoDB Community | 6 + | https://www.mongodb.com/try/download/community |

> **Tkinter** is included with standard Python — no install needed.

---

## 🚀 Setup & Run

### 1 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### 2 — Start MongoDB

**Windows**
```bash
# If installed as a service it may already be running.
# Otherwise start it manually:
"C:\Program Files\MongoDB\Server\6.0\bin\mongod.exe"
```

**macOS (Homebrew)**
```bash
brew services start mongodb-community
```

**Linux**
```bash
sudo systemctl start mongod
```

### 3 — Run the application

```bash
python app.py
```

---

## 🖥️ Features

| Feature | Description |
|---------|-------------|
| **Add User** | Fill the form and click ➕ Add User |
| **Display Users** | Table loads automatically on startup |
| **Search** | Type anything in the search bar — results update live |
| **Update** | Click a row → edit fields → click ✏️ Update User |
| **Delete** | Click a row → click 🗑️ Delete User → confirm prompt |

### Input Validation
- No empty fields allowed
- Birth Date must be `DD/MM/YYYY`
- Phone must be exactly **10 digits**
- Phone number must be **unique** (enforced in both app and DB)

---

## 🗄️ MongoDB Schema

Database: `user_management_db`  
Collection: `users`

```json
{
  "_id":         "ObjectId (auto)",
  "first_name":  "string",
  "last_name":   "string",
  "birth_date":  "string  DD/MM/YYYY",
  "birth_place": "string",
  "phone":       "string  (unique index)"
}
```

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `Cannot connect to MongoDB` | Make sure `mongod` is running on port 27017 |
| `ModuleNotFoundError: pymongo` | Run `pip install -r requirements.txt` |
| Blank window on Linux | Install `python3-tk`: `sudo apt install python3-tk` |
