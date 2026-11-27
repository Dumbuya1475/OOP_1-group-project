"""Password helpers and sign-in dialogs for ClassTrack."""
import hashlib
import hmac
import secrets

from PyQt6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from database import db, Database


def password_hash(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 310_000)
    return f"pbkdf2_sha256$310000${salt}${digest.hex()}"


def password_matches(password, stored):
    try:
        _, rounds, salt, expected = stored.split("$")
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), int(rounds)).hex()
        return hmac.compare_digest(digest, expected)
    except (ValueError, TypeError):
        return False


def show_error(parent, exc):
    QMessageBox.critical(parent, "ClassTrack", Database.display_error(exc))


class AuthDialog(QDialog):
    def __init__(self, first_run=False):
        super().__init__()
        self.first_run, self.user = first_run, None
        self.setWindowTitle("Set up ClassTrack" if first_run else "Sign in to ClassTrack")
        self.setMinimumWidth(380)
        layout = QVBoxLayout(self)
        title = QLabel("Create your administrator account" if first_run else "Welcome back")
        title.setObjectName("authTitle")
        layout.addWidget(title)
        form = QFormLayout()
        self.name = QLineEdit(); self.name.setPlaceholderText("Full name")
        self.email = QLineEdit(); self.email.setPlaceholderText("name@school.com")
        self.password = QLineEdit(); self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setPlaceholderText("At least 8 characters")
        form.addRow("Full name", self.name); form.addRow("Email", self.email); form.addRow("Password", self.password)
        if not first_run:
            self.name.hide()
            form.labelForField(self.name).hide()
        layout.addLayout(form)
        button = QPushButton("Create account" if first_run else "Sign in")
        button.setObjectName("primaryButton"); button.clicked.connect(self.submit); layout.addWidget(button)
        self.password.returnPressed.connect(self.submit)

    def submit(self):
        name, email, password = self.name.text().strip(), self.email.text().strip().lower(), self.password.text()
        if not email or not password or (self.first_run and not name):
            QMessageBox.warning(self, "Missing details", "Complete all required fields."); return
        if self.first_run and len(password) < 8:
            QMessageBox.warning(self, "Password too short", "Use at least 8 characters."); return
        try:
            if self.first_run:
                self.user = db.execute("INSERT INTO administrators(full_name,email,password_hash) VALUES (%s,%s,%s) RETURNING administrator_id AS user_id,full_name,email,'Administrator' AS role", (name,email,password_hash(password)), returning=True)
            else:
                row = db.fetch_one("SELECT administrator_id AS user_id,full_name,email,password_hash,'Administrator' AS role FROM administrators WHERE lower(email)=lower(%s) AND is_active", (email,))
                if not row:
                    row = db.fetch_one("SELECT teacher_id AS user_id,full_name,email,password_hash,'Teacher' AS role FROM teachers WHERE lower(email)=lower(%s) AND is_active", (email,))
                if not row or not password_matches(password, row["password_hash"]):
                    QMessageBox.warning(self, "Sign-in failed", "Email or password is incorrect."); return
                row.pop("password_hash", None); self.user = row
            self.accept()
        except Exception as exc: show_error(self, exc)
