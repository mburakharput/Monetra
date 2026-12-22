"""Transactional Alembic operations after the original SQLite v1–4 bootstrap."""

import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from sqlalchemy.pool import NullPool
from alembic.migration import MigrationContext
from alembic.operations import Operations
from pydantic import BaseModel, Field, field_validator


class Base(DeclarativeBase):
    pass


class Grade(Base):
    __tablename__ = "grade"
    kind: Mapped[str] = mapped_column(primary_key=True)
    rank: Mapped[int] = mapped_column(primary_key=True)
    label: Mapped[str]


class Scales(BaseModel):
    banknote: list[str] = Field(min_length=1, max_length=24)
    coin: list[str] = Field(min_length=1, max_length=24)

    @field_validator("banknote", "coin")
    @classmethod
    def valid(cls, values):
        result = [x.strip() for x in values]
        if any(
            not x or len(x) > 80 or "," in x or x.casefold() == "belirtilmedi"
            for x in result
        ) or len({x.casefold() for x in result}) != len(result):
            raise ValueError("Geçersiz kondisyon listesi.")
        return result


def engine_for(path):
    engine = sa.create_engine(
        sa.URL.create("sqlite", database=str(path.resolve())), poolclass=NullPool
    )

    @sa.event.listens_for(engine, "connect")
    def setup(conn, _):
        conn.execute("PRAGMA foreign_keys=ON")

    return engine


def migrate(engine):
    with engine.begin() as conn:
        conn.exec_driver_sql("BEGIN IMMEDIATE")
        version = conn.exec_driver_sql("PRAGMA user_version").scalar_one()
        ctx = MigrationContext.configure(conn)
        if version == 5 and ctx.get_current_revision() == "0005":
            return
        if version != 4 or ctx.get_current_revision() is not None:
            raise RuntimeError("Veritabanı sürümleri uyuşmuyor. Geçiş durduruldu.")
        op = Operations(ctx)
        op.create_table(
            "grade",
            sa.Column("kind", sa.String, primary_key=True),
            sa.Column("rank", sa.Integer, primary_key=True),
            sa.Column("label", sa.String, nullable=False),
        )
        for kind in ("banknote", "coin"):
            conn.execute(
                sa.insert(Grade),
                [
                    dict(kind=kind, rank=i, label=g)
                    for i, g in enumerate(["UNC", "AU", "XF", "VF", "F", "G"])
                ],
            )
        op.add_column(
            "variant",
            sa.Column("excluded", sa.Integer, nullable=False, server_default="0"),
        )
        op.add_column(
            "variant",
            sa.Column("collectible", sa.Integer, nullable=False, server_default="0"),
        )
        for col in ("grade_at_date", "grade_note"):
            op.add_column(
                "valuation", sa.Column(col, sa.Text, nullable=False, server_default="")
            )
        op.create_table(
            "currency_period",
            sa.Column("id", sa.Text, primary_key=True),
            sa.Column("country_id", sa.Text, nullable=False),
            sa.Column("currency_id", sa.Text, nullable=False),
            sa.Column("start", sa.Text, nullable=False),
            sa.Column("end", sa.Text),
            sa.Column("successor_id", sa.Text),
            sa.Column("factor", sa.Text),
            sa.Column("subunit", sa.Text),
            sa.Column("source_url", sa.Text, nullable=False),
            sa.Column("checked_on", sa.Text, nullable=False),
            sa.ForeignKeyConstraint(["country_id"], ["country.id"]),
            sa.ForeignKeyConstraint(["currency_id"], ["currency.id"]),
            sa.ForeignKeyConstraint(["successor_id"], ["currency.id"]),
        )
        op.create_table(
            "alembic_version", sa.Column("version_num", sa.String(32), primary_key=True)
        )
        conn.exec_driver_sql("INSERT INTO alembic_version VALUES ('0005')")
        if conn.exec_driver_sql("PRAGMA foreign_key_check").first():
            raise RuntimeError("Geçersiz veri bağlantısı.")
        conn.exec_driver_sql("PRAGMA user_version=5")


def grades(engine):
    with Session(engine) as session:
        result = {"banknote": [], "coin": []}
        for g in session.scalars(sa.select(Grade).order_by(Grade.rank)):
            result[g.kind].append(g.label)
        return result


def save_grades(engine, data):
    try:
        scales = Scales.model_validate(data)
    except ValueError:
        raise ValueError(
            "Her tür için virgülle ayrılmış 1–24 farklı kondisyon girin."
        ) from None
    with Session(engine) as session, session.begin():
        session.execute(sa.delete(Grade))
        for kind, labels in scales.model_dump().items():
            session.add_all(
                Grade(kind=kind, rank=i, label=x) for i, x in enumerate(labels)
            )
