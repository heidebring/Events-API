from models import User


def test_set_password_hash():
    """Tests that the password hash is set and its not the password itself"""

    user = User(username="testuser")
    user.set_password("testpassword")

    assert user.password_hash != "testpassword"
    assert user.password_hash is not None


def test_check_password_correct():
    """Tests that the password is set correctly"""

    user = User(username="testuser")
    user.set_password("testpassword")

    assert user.check_password("testpassword") == True


def test_check_password_wrong():
    """Tests that the password checking fails with the wrong password"""

    user = User(username="testuser")
    user.set_password("testpassword")

    assert user.check_password("wrongpassword") == False
