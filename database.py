"""
database.py
Локальная база данных SQLite через SQLAlchemy ORM.
PostgreSQL не нужен — всё хранится в файле invoices.db
"""

from datetime import datetime
from sqlalchemy import (
    create_engine, Column, Integer, String, Text, DateTime
)
from sqlalchemy.orm import declarative_base, sessionmaker

# ─── Подключение к SQLite (файл создаётся автоматически) ──────────────────────
DATABASE_URL = "sqlite:///invoices.db"
engine  = create_engine(DATABASE_URL, connect_args={"check_same_thread": False}, echo=False)
Session = sessionmaker(bind=engine)
Base    = declarative_base()


# ═══════════════════════════════════════════════════════════════════════════════
# Модель таблицы
# ═══════════════════════════════════════════════════════════════════════════════

class Invoice(Base):
    __tablename__ = "invoices"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    filename       = Column(String(255), nullable=True)
    invoice_number = Column(String(100), nullable=True)
    amount         = Column(String(100), nullable=True)
    date           = Column(String(50),  nullable=True)
    vendor         = Column(String(255), nullable=True)
    email          = Column(String(255), nullable=True)
    raw_text       = Column(Text,        nullable=True)
    created_at     = Column(DateTime, default=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id":             self.id,
            "filename":       self.filename,
            "invoice_number": self.invoice_number,
            "amount":         self.amount,
            "date":           self.date,
            "vendor":         self.vendor,
            "email":          self.email,
            "created_at":     self.created_at.strftime("%Y-%m-%d %H:%M") if self.created_at else None,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# Функции работы с БД
# ═══════════════════════════════════════════════════════════════════════════════

def init_db() -> None:
    """Создаёт таблицы, если их ещё нет."""
    Base.metadata.create_all(engine)


def save_invoice(data: dict, filename: str, raw_text: str = "") -> bool:
    """Сохраняет извлечённые данные в таблицу invoices."""
    session = Session()
    try:
        record = Invoice(
            filename       = filename,
            invoice_number = data.get("invoice_number"),
            amount         = data.get("amount"),
            date           = data.get("date"),
            vendor         = data.get("vendor"),
            email          = data.get("email"),
            raw_text       = raw_text[:5000] if raw_text else "",
        )
        session.add(record)
        session.commit()
        return True
    except Exception:
        session.rollback()
        return False
    finally:
        session.close()


def get_all_invoices() -> list[Invoice]:
    """Возвращает все записи, отсортированные по дате добавления."""
    session = Session()
    try:
        return session.query(Invoice).order_by(Invoice.created_at.desc()).all()
    finally:
        session.close()


def delete_invoice(invoice_id: int) -> bool:
    """Удаляет запись по ID."""
    session = Session()
    try:
        record = session.query(Invoice).filter(Invoice.id == invoice_id).first()
        if record:
            session.delete(record)
            session.commit()
            return True
        return False
    except Exception:
        session.rollback()
        return False
    finally:
        session.close()
