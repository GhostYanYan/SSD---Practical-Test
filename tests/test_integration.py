import time
import requests
import mysql.connector

BASE_URL = "http://localhost:5000"


def test_home_page_loads():
    r = requests.get(BASE_URL + "/")
    assert r.status_code == 200
    assert "Search" in r.text


def test_valid_search_is_logged_to_db():
    term = "integrationtest123"
    r = requests.post(BASE_URL + "/search", data={"q": term})
    assert r.status_code == 200
    assert term in r.text

    time.sleep(1)  # let the write settle
    conn = mysql.connector.connect(
        host="localhost", port=3306,
        user="appuser", password="apppassword", database="searchdb",
    )
    cursor = conn.cursor()
    cursor.execute("SELECT search_query FROM `2402621` WHERE search_query = %s", (term,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    assert row is not None


def test_sql_injection_payload_is_rejected():
    r = requests.post(BASE_URL + "/search", data={"q": "' OR 1=1 --"})
    assert r.status_code == 200
    assert "Invalid search term" in r.text


def test_oversized_input_is_rejected():
    r = requests.post(BASE_URL + "/search", data={"q": "a" * 51})
    assert r.status_code == 200
    assert "Invalid search term" in r.text
