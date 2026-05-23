"""
Playwright tests for HabitFlow web app.
Run: venv/bin/python3 test_app.py
"""

import threading, time, sys
from playwright.sync_api import sync_playwright, expect
import app as flask_app

BASE = "http://localhost:5050"

def start_server():
    flask_app.app.run(port=5050, debug=False, use_reloader=False)

def run_tests():
    thread = threading.Thread(target=start_server, daemon=True)
    thread.start()
    time.sleep(1.5)  # wait for Flask to start

    passed = failed = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page    = browser.new_page()

        def ok(name):
            nonlocal passed
            passed += 1
            print(f"  ✅  {name}")

        def fail(name, err):
            nonlocal failed
            failed += 1
            print(f"  ❌  {name}: {err}")

        print("\n── HabitFlow Playwright Tests ──────────────────────")

        # 1. Page loads
        try:
            page.goto(BASE)
            expect(page.locator("h1")).to_have_text("HabitFlow")
            ok("Page loads with correct title")
        except Exception as e:
            fail("Page loads", e)

        # 2. Add a habit
        try:
            page.fill("#habit-input", "Morning Run")
            page.click("button:has-text('+ Add Habit')")
            page.wait_for_selector(".habit-row")
            expect(page.locator(".habit-name").first).to_contain_text("Morning Run")
            ok("Add habit")
        except Exception as e:
            fail("Add habit", e)

        # 3. Add second habit
        try:
            page.fill("#habit-input", "Read 30 min")
            page.keyboard.press("Enter")
            page.wait_for_timeout(400)
            expect(page.locator(".habit-row")).to_have_count(2)
            ok("Add second habit via Enter key")
        except Exception as e:
            fail("Add second habit", e)

        # 4. Duplicate rejected
        try:
            page.fill("#habit-input", "Morning Run")
            page.click("button:has-text('+ Add Habit')")
            page.wait_for_timeout(400)
            expect(page.locator("#toast")).to_contain_text("already exists")
            ok("Duplicate habit rejected")
        except Exception as e:
            fail("Duplicate rejected", e)

        # 5. Mark done
        try:
            page.locator(".habit-row").first.click()
            page.click("button:has-text('Mark Done')")
            page.wait_for_timeout(400)
            expect(page.locator(".habit-streak").first).to_contain_text("1 day(s)")
            ok("Mark habit done — streak increments")
        except Exception as e:
            fail("Mark done", e)

        # 6. Mark done twice blocked
        try:
            page.locator(".habit-row").first.click()
            page.click("button:has-text('Mark Done')")
            page.wait_for_timeout(400)
            expect(page.locator("#toast")).to_contain_text("Already marked done")
            ok("Cannot mark done twice in same day")
        except Exception as e:
            fail("Double mark blocked", e)

        # 7. Delete habit
        try:
            page.locator(".habit-row").nth(1).click()
            page.on("dialog", lambda d: d.accept())
            page.click("button:has-text('Delete')")
            page.wait_for_timeout(400)
            expect(page.locator(".habit-row")).to_have_count(1)
            ok("Delete habit")
        except Exception as e:
            fail("Delete habit", e)

        # 8. Reset all
        try:
            page.on("dialog", lambda d: d.accept())
            page.click("button:has-text('Reset All')")
            page.wait_for_timeout(400)
            expect(page.locator(".empty-state")).to_be_visible()
            ok("Reset all clears habits")
        except Exception as e:
            fail("Reset all", e)

        browser.close()

    print(f"\n── Results: {passed} passed, {failed} failed ──────────────")
    sys.exit(0 if failed == 0 else 1)

if __name__ == "__main__":
    run_tests()
