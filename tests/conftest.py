from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.celery_app import celery_app
from app.db.base import Base
from app.db.session import configure_database, get_engine
from app.main import create_app


@pytest.fixture()
def client(tmp_path) -> Iterator[TestClient]:
    database_url = f"sqlite+pysqlite:///{tmp_path / 'test.db'}"
    configure_database(database_url)
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    celery_app.conf.update(
        broker_url="memory://",
        result_backend="cache+memory://",
        task_always_eager=True,
        task_store_eager_result=True,
        task_eager_propagates=True,
    )

    with TestClient(create_app()) as test_client:
        yield test_client

    Base.metadata.drop_all(bind=engine)
    configure_database(None)
