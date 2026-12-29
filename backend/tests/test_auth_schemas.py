import pytest
from pydantic import ValidationError
from app.auth_schemas import UserRegister

def test_name_normalization():
    user = UserRegister(email="demo@example.com", display_name="  Demo  ", password="local-test-password")
    assert user.display_name == "Demo"

@pytest.mark.parametrize("email,name,password", [
    ("demo@example.com", "Demo", "short"),
    ("invalid-email", "Demo", "local-test-password"),
    ("demo@example.com", "   ", "local-test-password")
])
def test_invalid_registration(email, name, password):
    with pytest.raises(ValidationError):
        UserRegister(email=email, display_name=name, password=password)
