from uuid import UUID

from sqlalchemy import String, Uuid, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.database import Base


class DocumentCollaboration(Base):
    __tablename__ = "document_collaboration"

    document_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("document.id", ondelete="CASCADE"),
        primary_key=True
    )

    room_id: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True
    )

    initial_update_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    document: Mapped["Document"] = relationship(
        "Document",
        back_populates="collaboration"
    )
