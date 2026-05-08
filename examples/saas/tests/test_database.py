from sqlalchemy import text
from sqlmodel import Session, SQLModel, select

import app.auth.models
import app.models  # noqa: F401
from app.models import Item


def test_database_session_executes_select(session: Session) -> None:
    assert session.execute(text("SELECT 1")).scalar_one() == 1


def test_models_are_registered() -> None:
    assert SQLModel.metadata.tables


def test_sample_model_crud(session: Session) -> None:
    item = Item(name="first item", description="created in a test")
    session.add(item)
    session.commit()
    session.refresh(item)

    saved = session.get(Item, item.id)

    assert saved is not None
    assert saved.name == "first item"


def test_transaction_rollback_fixture_isolation(session: Session) -> None:
    assert session.exec(select(Item)).all() == []
