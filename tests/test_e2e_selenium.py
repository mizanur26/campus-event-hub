"""Selenium End-to-End (E2E) browser test for CampusEventHub Web UI."""

from __future__ import annotations

import socket
import threading
import time
from pathlib import Path

import pytest
import uvicorn
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from app.main import create_app


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.mark.e2e
def test_selenium_end_to_end_user_event_and_ticket_booking(tmp_path: Path) -> None:
    port = _find_free_port()
    app = create_app(db_path=tmp_path / "e2e_selenium.db")
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)

    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    # Wait until server is accepting connections
    for _ in range(30):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.2):
                break
        except OSError:
            time.sleep(0.1)

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")

    driver = webdriver.Chrome(options=options)
    wait = WebDriverWait(driver, 10)

    try:
        driver.get(f"http://127.0.0.1:{port}/")
        assert "CampusEventHub" in driver.title

        # Step 1: Register an organizer
        driver.find_element(By.ID, "user-name").send_keys("Prof. Tariqul Islam")
        driver.find_element(By.ID, "user-email").send_keys("tariqul@ruet.ac.bd")
        Select(driver.find_element(By.ID, "user-role")).select_by_value("organizer")
        driver.find_element(By.ID, "btn-create-user").click()

        wait.until(
            EC.text_to_be_present_in_element((By.ID, "status-banner"), "User registered: Prof. Tariqul Islam")
        )
        assert driver.find_element(By.ID, "kpi-users").text == "1"

        # Step 2: Publish an event
        driver.find_element(By.ID, "event-title").send_keys("RUET Software Expo 2026")
        driver.find_element(By.ID, "event-description").send_keys("Showcase of CSE 3206 sessional projects")
        driver.find_element(By.ID, "btn-create-event").click()

        wait.until(
            EC.text_to_be_present_in_element((By.ID, "status-banner"), "Event published: RUET Software Expo 2026")
        )
        assert driver.find_element(By.ID, "kpi-events").text == "1"

        # Step 3: Book a ticket
        Select(driver.find_element(By.ID, "booking-ticket-type")).select_by_value("vip")
        Select(driver.find_element(By.ID, "booking-strategy")).select_by_value("early_bird")
        Select(driver.find_element(By.ID, "booking-provider")).select_by_value("stripe")
        driver.find_element(By.ID, "btn-book-ticket").click()

        wait.until(
            EC.text_to_be_present_in_element((By.ID, "status-banner"), "Booking CONFIRMED: VIP-")
        )
        assert driver.find_element(By.ID, "kpi-registrations").text == "1"
        assert float(driver.find_element(By.ID, "kpi-revenue").text) > 0
        assert "EMAIL" in driver.find_element(By.ID, "notifications-list").text
    finally:
        driver.quit()
        server.should_exit = True
        thread.join(timeout=5)
