"""
    Utility to use KU Leuven RFID scanners
"""

import requests


def get_access_token(token_url: str, client_id: str, client_secret: str) -> str | None:
    """
    Fetches Authenication Token for use of KU Leuven Card API from KU Leuven Platform

    Parameters:
        token_url (str): url where you request the acces token
        client_id (str): client id provided by the KU Leuven
        client_secret (str): client secret provided by the KU Leuven

    Returns:
        token (str): Authentication token for accessing the Student Card API of the KU Leuven
    """
    try:
        response = requests.post(
            token_url,
            data={"grant_type": "client_credentials"},
            auth=(client_id, client_secret),
        )
        return response.json().get("access_token")
    except Exception:
        return None


def fetch_kuleuven_profile(token: str, serial: str, card_id: str, api_url: str) -> dict | None:
    """
    Fetches the profile from KU Leuven using the Student Card API.

    Parameters:
        token (str): api authentication token
        serial (str): serial number of the card
        card_id (str): card identifier
        api_url (str): url to acces the api

    Returns:
        profile (dict): KU Leuven Profile of user

    """
    try:
        response = requests.post(
            api_url,
            json={"serialNr": serial, "cardAppId": card_id},
            headers={
                "Content-Type": "application/json",
                "Accept": "*/*",
                "Authorization": f"Bearer {token}",
            }
        )

        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception:
        return None
