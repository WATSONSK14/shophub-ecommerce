import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import Token, User
from datetime import datetime, timezone

@pytest.fixture()
def create_token():
    def _create_token(user,**kwargs):
        token = Token(
            token=kwargs.get("token", "fake-token"),
            user_id=user.id,
            is_active=kwargs.get("is_active", True),
            reason=kwargs.get("reason", "register"),
        )
        db.session.add(token)
        db.session.commit()

        return token
    return _create_token


@pytest.fixture()
def create_user():
    def _create_user(**kwargs):
        user = User(
            username=kwargs.get("username", "test_user"),
            email=kwargs.get("email", "test_email@gmail.com"),
            password=kwargs.get("password", "1234567"),
            is_verified=kwargs.get("is_verified", False),
            is_admin=kwargs.get("is_admin", False),
        )
        db.session.add(user)
        db.session.commit()
        return user
    return _create_user

def test_token_model_create_success(app, create_user, create_token):
    user = create_user()
    token = create_token(user)
    saved_token = db.session.get(Token, token.id)

    assert saved_token is not None
    assert saved_token.is_active == True
    assert saved_token.user_id == user.id


def test_token_model_user_id_is_not_nullable(app):
    token = Token(
        token="fake-token",
        user_id=None,
        is_active=True,
        reason="register",
    )
    db.session.add(token)
    
    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()


def test_token_model_token_is_not_nullable(app, create_user, create_token):
    user = create_user()

    with pytest.raises(IntegrityError):
        create_token(user, token=None)
    db.session.rollback()


def test_token_model_reason_is_not_nullable(app, create_user, create_token):
    user = create_user()

    with pytest.raises(IntegrityError):
        create_token(user, reason=None)
    db.session.rollback()

def test_token_created_at_is_set(app, create_user, create_token):
    user = create_user()
    token = create_token(user)

    assert token.created_at is not None
    assert isinstance(token.created_at, datetime)


def test_token_default_is_active(app, create_user):
    user = create_user()

    token = Token(
        token="fake-token",
        user_id=user.id,
        reason="register"
    )
    db.session.add(token)
    db.session.commit()

    assert token.is_active is True


def test_token_invalid_user_id(app):
    token = Token(
        token="fake-token",
        user_id=999999,
        reason="register"
    )
    db.session.add(token)

    with pytest.raises(IntegrityError):
        db.session.commit()
    db.session.rollback()