"""
    Common Hasing for some values to be used
"""

import hashlib


def hash_value(value: str):
    """
    Hashes a value so it can not be read normaly. Decrypting not possible in the current setup (only brute force)

    Paramters:
        value: This is the value that needs to be encoded(hashed)
    Returns:
        returns: hashed value
    """
    return hashlib.sha256(value.encode()).hexdigest()


def is_hashed_value(value: str):
    """
    Checks if value is a hashed value by checking if hashed value properties are met

    Paramters:
        value: value to check if properties of hashed value are valid
    Returns:
        returns: True if hash value, False otherwise (Boolean)
    """
    return len(value) == 64 and all(c in '0123456789abcdef' for c in value)
