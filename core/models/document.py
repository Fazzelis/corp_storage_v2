from uuid import UUID, uuid4
from datetime import datetime

from sqlalchemy import String, Uuid, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.database import Base


class Document(Base):
    __tablename__ = "document"

    id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid4
    )

    project_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("project.id", ondelete="CASCADE"),
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    document_path: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
        unique=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=datetime.utcnow
    )

    created_by: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("user.id"),
        nullable=False
    )

    project: Mapped["Project"] = relationship(
        "Project",
        back_populates="documents"
    )

    creator: Mapped["User"] = relationship(
        "User",
        back_populates="owned_documents"
    )

    collaboration: Mapped["DocimentCollaboration"] = relationship(
        "DocumentCollaboration",
        back_populates="document",
        uselist=False,
        cascade="all, delete-orphan"
    )
