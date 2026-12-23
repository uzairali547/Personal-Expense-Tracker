import hashlib
import os
import sqlite3
from typing import Dict, List, Optional, Tuple


class DatabaseManager:
    def __init__(self, db_name: str = "expense_tracker.db") -> None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.db_path = os.path.join(base_dir, db_name)
        self.schema_path = os.path.join(base_dir, "schema.sql")
        self.initialize_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def initialize_db(self) -> None:
        with open(self.schema_path, "r", encoding="utf-8") as schema_file:
            schema_sql = schema_file.read()
        with self._get_connection() as conn:
            conn.executescript(schema_sql)
            conn.commit()

    @staticmethod
    def _hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        if salt is None:
            salt = os.urandom(16).hex()
        pwd_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt),
            100_000,
        ).hex()
        return pwd_hash, salt

    def register_user(
        self, full_name: str, username: str, email: str, password: str
    ) -> Tuple[bool, str]:
        full_name = full_name.strip()
        username = username.strip()
        email = email.strip().lower()

        if not full_name or not username or not email or not password:
            return False, "All fields are required."

        pwd_hash, salt = self._hash_password(password)
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO users (full_name, username, email, password_hash, salt)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (full_name, username, email, pwd_hash, salt),
                )
                conn.commit()
            return True, "Account created successfully! You can now log in."
        except sqlite3.IntegrityError as exc:
            err = str(exc).lower()
            if "username" in err:
                return False, "That username is already taken."
            if "email" in err:
                return False, "An account with this email already exists."
            return False, "Username or email already exists."
        except sqlite3.Error as exc:
            return False, f"Database error: {exc}"

    def authenticate_user(self, identifier: str, password: str) -> Optional[Dict]:
        identifier = identifier.strip()
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, full_name, username, email, password_hash, salt
                FROM users
                WHERE username = ? OR LOWER(email) = LOWER(?)
                """,
                (identifier, identifier),
            )
            row = cursor.fetchone()

        if not row:
            return None

        user_id, full_name, username, email, stored_hash, salt = row
        check_hash, _ = self._hash_password(password, salt)
        if check_hash == stored_hash:
            return {
                "id": user_id,
                "full_name": full_name,
                "username": username,
                "email": email,
            }
        return None

    def add_transaction(
        self,
        user_id: int,
        trans_type: str,
        category: str,
        amount: float,
        description: str,
        date_str: str,
    ) -> Tuple[bool, str]:
        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO transactions (user_id, type, category, amount, description, date)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, trans_type, category, amount, description.strip(), date_str),
                )
                conn.commit()
            return True, "Transaction added successfully."
        except sqlite3.Error as exc:
            return False, f"Failed to add transaction: {exc}"

    def update_transaction(
        self,
        trans_id: int,
        user_id: int,
        trans_type: str,
        category: str,
        amount: float,
        description: str,
        date_str: str,
    ) -> Tuple[bool, str]:
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    """
                    UPDATE transactions
                    SET type = ?, category = ?, amount = ?, description = ?, date = ?
                    WHERE id = ? AND user_id = ?
                    """,
                    (
                        trans_type,
                        category,
                        amount,
                        description.strip(),
                        date_str,
                        trans_id,
                        user_id,
                    ),
                )
                conn.commit()
                if cursor.rowcount == 0:
                    return False, "Transaction not found."
            return True, "Transaction updated successfully."
        except sqlite3.Error as exc:
            return False, f"Failed to update transaction: {exc}"

    def delete_transaction(self, trans_id: int, user_id: int) -> Tuple[bool, str]:
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    "DELETE FROM transactions WHERE id = ? AND user_id = ?",
                    (trans_id, user_id),
                )
                conn.commit()
                if cursor.rowcount == 0:
                    return False, "Transaction not found."
            return True, "Transaction deleted successfully."
        except sqlite3.Error as exc:
            return False, f"Failed to delete transaction: {exc}"

    def get_transactions(
        self,
        user_id: int,
        search_text: str = "",
        category_filter: str = "All",
        type_filter: str = "All",
    ) -> List[Tuple]:
        query = """
            SELECT id, type, category, amount, description, date
            FROM transactions
            WHERE user_id = ?
        """
        params: List = [user_id]

        if type_filter != "All":
            query += " AND type = ?"
            params.append(type_filter)

        if category_filter != "All":
            query += " AND category = ?"
            params.append(category_filter)

        if search_text.strip():
            like_val = f"%{search_text.strip()}%"
            query += " AND (description LIKE ? OR category LIKE ? OR date LIKE ?)"
            params.extend([like_val, like_val, like_val])

        query += " ORDER BY date DESC, id DESC"

        with self._get_connection() as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchall()

    def get_summary(self, user_id: int) -> Dict[str, float]:
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT
                    COALESCE(SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END), 0),
                    COALESCE(SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END), 0),
                    COUNT(*)
                FROM transactions
                WHERE user_id = ?
                """,
                (user_id,),
            )
            income, expense, count = cursor.fetchone()
        return {
            "total_income": float(income),
            "total_expense": float(expense),
            "balance": float(income) - float(expense),
            "count": int(count),
        }

    def get_category_breakdown(
        self, user_id: int, trans_type: str = "Expense"
    ) -> List[Tuple[str, float]]:
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT category, SUM(amount) AS total
                FROM transactions
                WHERE user_id = ? AND type = ?
                GROUP BY category
                ORDER BY total DESC
                """,
                (user_id, trans_type),
            )
            return [(row[0], float(row[1])) for row in cursor.fetchall()]