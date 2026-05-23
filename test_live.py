"""
Live Playwright test against the deployed Vercel URL.
"""

import sys
from playwright.sync_api import sync_playwright, expect

BASE = "https://habit-flow-tracker-mu.vercel.app"

def run():
    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page    = browser.new_page()

        def ok(name):
            results.append(("PASS", name))
            print(f"  ✅  {name}")

        def fail(name, err=""):
            results.append(("FAIL", name, str(err)))
            print(f"  ❌  {name}")
            if err: print(f"       → {err}")

        print(f"\n── Live Tests: {BASE} ──────────────────────────────")

        # 1. Page loads
        try:
            page.goto(BASE, timeout=15000)
            page.wait_for_load_state("networkidle")
            ok("Page loads")
        except Exception as e:
            fail("Page loads", e); browser.close(); sys.exit(1)

        # 2. Title visible
        try:
            expect(page.locator("h1")).to_have_text("HabitFlow", timeout=5000)
            ok("Title visible")
        except Exception as e:
            fail("Title visible", e)

        # 3. Input field present
        try:
            expect(page.locator("#habit-input")).to_be_visible()
            ok("Input field visible")
        except Exception as e:
            fail("Input field visible", e)

        # 4. Add Habit button present
        try:
            expect(page.locator("button:has-text('+ Add Habit')")).to_be_visible()
            ok("Add Habit button visible")
        except Exception as e:
            fail("Add Habit button visible", e)

        # 5. Add a habit
        try:
            page.fill("#habit-input", "Test Habit Live")
            page.click("button:has-text('+ Add Habit')")
            page.wait_for_timeout(1500)
            body = page.locator("body").inner_text()
            if "Test Habit Live" in body:
                ok("Add habit — appears in list")
            else:
                fail("Add habit — did NOT appear in list")
        except Exception as e:
            fail("Add habit", e)

        # 6. Mark Done button present
        try:
            expect(page.locator("button:has-text('Mark Done')")).to_be_visible()
            ok("Mark Done button visible")
        except Exception as e:
            fail("Mark Done button visible", e)

        # 7. Mark habit done
        try:
            rows = page.locator(".habit-row")
            if rows.count() > 0:
                rows.first.click()
                page.click("button:has-text('Mark Done')")
                page.wait_for_timeout(1500)
                streak_text = page.locator(".habit-streak").first.inner_text()
                if "1" in streak_text:
                    ok("Mark Done — streak increments to 1")
                else:
                    fail("Mark Done — streak did not increment", f"got: {streak_text}")
            else:
                fail("Mark Done — no habit rows found to click")
        except Exception as e:
            fail("Mark Done", e)

        # 8. Delete habit
        try:
            rows = page.locator(".habit-row")
            if rows.count() > 0:
                rows.first.click()
                page.once("dialog", lambda d: d.accept())
                page.click("button:has-text('Delete')")
                page.wait_for_timeout(1500)
                ok("Delete habit")
            else:
                fail("Delete — no rows to delete")
        except Exception as e:
            fail("Delete habit", e)

        # 9. API health check
        try:
            api = page.request.get(f"{BASE}/api/habits")
            if api.status == 200:
                ok(f"GET /api/habits → 200")
            else:
                fail(f"GET /api/habits", f"status {api.status}")
        except Exception as e:
            fail("GET /api/habits", e)

        # 10. Console errors
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.reload()
        page.wait_for_load_state("networkidle")
        if not errors:
            ok("No JS console errors")
        else:
            fail("JS console errors found", "; ".join(errors[:3]))

        browser.close()

    passed = sum(1 for r in results if r[0] == "PASS")
    failed = sum(1 for r in results if r[0] == "FAIL")
    print(f"\n── Results: {passed} passed, {failed} failed ─────────────────")

    if failed:
        print("\n── Failed tests:")
        for r in results:
            if r[0] == "FAIL":
                print(f"   ❌ {r[1]}" + (f": {r[2]}" if len(r) > 2 else ""))

    sys.exit(0 if failed == 0 else 1)

if __name__ == "__main__":
    run()
