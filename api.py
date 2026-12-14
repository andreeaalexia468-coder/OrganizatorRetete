
import requests

API_URL = "https://www.themealdb.com/api/json/v1/1"


def cauta_dupa_nume(nume):
    raspuns = requests.get(
        f"{API_URL}/search.php",
        params={"s": nume},
        timeout=10
    )
    raspuns.raise_for_status()

    date = raspuns.json()
    return date["meals"] or []


def cauta_dupa_ingredient(ingredient):
    raspuns = requests.get(
        f"{API_URL}/filter.php",
        params={"i": ingredient},
        timeout=10
    )
    raspuns.raise_for_status()

    date = raspuns.json()
    return date["meals"] or []


def detalii_reteta(id_reteta):
    raspuns = requests.get(
        f"{API_URL}/lookup.php",
        params={"i": id_reteta},
        timeout=10
    )
    raspuns.raise_for_status()

    date = raspuns.json()

    if date["meals"]:
        return date["meals"][0]

    return None


def reteta_random():
    raspuns = requests.get(
        f"{API_URL}/random.php",
        timeout=10
    )
    raspuns.raise_for_status()

    date = raspuns.json()

    if date["meals"]:
        return date["meals"][0]

    return None
