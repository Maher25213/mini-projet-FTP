"""
database.py  –  MongoDB data layer for the User Management System.
All database interactions are isolated here.
"""

from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, DuplicateKeyError
from bson import ObjectId
import tkinter.messagebox as mb


MONGO_URI   = "mongodb://localhost:27017/"
DB_NAME     = "user_management_db"
COLLECTION  = "users"


class Database:
    """Wraps MongoDB operations with clear error handling."""

    def __init__(self):
        try:
            self.client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
            # Force a connection check
            self.client.admin.command("ping")
            self.db   = self.client[DB_NAME]
            self.col  = self.db[COLLECTION]
            # Ensure phone is unique at DB level
            self.col.create_index("phone", unique=True)
        except ConnectionFailure:
            mb.showerror(
                "Database Connection Error",
                "Cannot connect to MongoDB.\n\n"
                "Please make sure MongoDB is running on localhost:27017\n"
                "and try again."
            )
            raise SystemExit(1)

    # ──────────────────────────────────────────
    #  CREATE
    # ──────────────────────────────────────────
    def add_user(self, data: dict) -> str:
        """Insert a new user document. Returns the inserted _id as string."""
        try:
            result = self.col.insert_one(data)
            return str(result.inserted_id)
        except DuplicateKeyError:
            mb.showerror("Duplicate Phone", "A user with this phone number already exists.")
            return None
        except Exception as exc:
            mb.showerror("Database Error", str(exc))
            return None

    # ──────────────────────────────────────────
    #  READ
    # ──────────────────────────────────────────
    def get_all_users(self) -> list:
        """Return all user documents."""
        try:
            return list(self.col.find())
        except Exception as exc:
            mb.showerror("Database Error", str(exc))
            return []

    def get_user_by_id(self, user_id: str) -> dict:
        """Return a single user document by _id string."""
        try:
            return self.col.find_one({"_id": ObjectId(user_id)}) or {}
        except Exception as exc:
            mb.showerror("Database Error", str(exc))
            return {}

    def search_users(self, query: str) -> list:
        """
        Full-text style search across all string fields.
        Uses case-insensitive regex so partial matches work.
        """
        if not query:
            return self.get_all_users()
        pattern = {"$regex": query, "$options": "i"}
        mongo_query = {
            "$or": [
                {"first_name":  pattern},
                {"last_name":   pattern},
                {"birth_date":  pattern},
                {"birth_place": pattern},
                {"phone":       pattern},
            ]
        }
        try:
            return list(self.col.find(mongo_query))
        except Exception as exc:
            mb.showerror("Database Error", str(exc))
            return []

    def count_users(self) -> int:
        try:
            return self.col.count_documents({})
        except Exception:
            return 0

    def phone_exists(self, phone: str, exclude_id: str = None) -> bool:
        """Return True if the phone is already taken (optionally ignore one document)."""
        query = {"phone": phone}
        if exclude_id:
            query["_id"] = {"$ne": ObjectId(exclude_id)}
        try:
            return self.col.count_documents(query) > 0
        except Exception:
            return False

    # ──────────────────────────────────────────
    #  UPDATE
    # ──────────────────────────────────────────
    def update_user(self, user_id: str, data: dict) -> bool:
        """Update the user document matching user_id."""
        try:
            result = self.col.update_one(
                {"_id": ObjectId(user_id)},
                {"$set": data}
            )
            return result.modified_count > 0
        except DuplicateKeyError:
            mb.showerror("Duplicate Phone", "Another user already has this phone number.")
            return False
        except Exception as exc:
            mb.showerror("Database Error", str(exc))
            return False

    # ──────────────────────────────────────────
    #  DELETE
    # ──────────────────────────────────────────
    def delete_user(self, user_id: str) -> bool:
        """Delete the user document matching user_id."""
        try:
            result = self.col.delete_one({"_id": ObjectId(user_id)})
            return result.deleted_count > 0
        except Exception as exc:
            mb.showerror("Database Error", str(exc))
            return False

    # ──────────────────────────────────────────
    #  Cleanup
    # ──────────────────────────────────────────
    def close(self):
        self.client.close()

