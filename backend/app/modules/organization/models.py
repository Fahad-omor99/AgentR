import enum
import uuid

from sqlalchemy import CheckConstraint, ForeignKey, String, true
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.models import TimestampMixin, enum_type, uuid_pk


class LocationType(enum.StrEnum):
    RESTAURANT = "restaurant"
    PRODUCTION_KITCHEN = "production_kitchen"


class Brand(TimestampMixin, Base):
    __tablename__ = "brands"

    id: Mapped[uuid.UUID] = uuid_pk()
    name: Mapped[str] = mapped_column(String(100), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

    locations: Mapped[list["Location"]] = relationship(back_populates="brand")


class Location(TimestampMixin, Base):
    __tablename__ = "locations"
    __table_args__ = (
        CheckConstraint(
            "type <> 'production_kitchen' OR brand_id IS NULL",
            name="kitchen_has_no_brand",
        ),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    name: Mapped[str] = mapped_column(String(120), unique=True)
    type: Mapped[LocationType] = mapped_column(enum_type(LocationType))
    brand_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("brands.id", ondelete="RESTRICT"), index=True
    )
    is_active: Mapped[bool] = mapped_column(default=True, server_default=true())

    brand: Mapped[Brand | None] = relationship(back_populates="locations")
