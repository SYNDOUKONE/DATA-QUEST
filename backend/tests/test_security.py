from app.security import hash_password, verify_password


def test_password_hashing_is_one_way_and_verifiable():
    hashed = hash_password("super-secret-password")

    assert hashed != "super-secret-password"
    assert verify_password("super-secret-password", hashed)
    assert not verify_password("wrong-password", hashed)
