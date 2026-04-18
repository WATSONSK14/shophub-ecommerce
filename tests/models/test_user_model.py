import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import User

@pytest.fixture
def create_user(app):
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

def test_create_user_success(app, create_user):

    user = create_user()
    saved_user = db.session.get(User, user.id)

    assert saved_user is not None
    assert saved_user.username == "test_user"
    assert saved_user.email == "test_email@gmail.com"


def test_user_default_values(app, create_user):

    user = create_user()
    saved_user = db.session.get(User, user.id)

    assert saved_user.is_admin is False
    assert saved_user.is_verified is False


def test_user_username_must_be_unique(app, create_user):
    create_user()
    with pytest.raises(IntegrityError):
        create_user(email="test2@gmail.com")

    db.session.rollback()


def test_user_email_must_be_unique(app, create_user):
    create_user()
    with pytest.raises(IntegrityError):
        create_user(username="deneme1234")

    db.session.rollback()
    

def test_user_last_email_send_can_be_none(app, create_user):
    user = create_user()
    saved_user = db.session.get(User, user.id)

    assert saved_user.last_email_send is None


def test_user_is_verified_can_be_true(app, create_user):
    user = create_user(is_verified=True)
    saved_user = db.session.get(User, user.id)

    assert saved_user.is_verified is True


def test_user_is_admin_can_be_true(app, create_user):
    user = create_user(is_admin=True)
    saved_user = db.session.get(User, user.id)

    assert saved_user.is_admin is True



def test_user_is_not_nullable(app):
    user = User()
    db.session.add(user)

    with pytest.raises(IntegrityError):
        db.session.commit()

    db.session.rollback()

