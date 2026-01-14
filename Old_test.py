from appium import webdriver
from appium.webdriver.common.appiumby import AppiumBy
from appium.options.android import UiAutomator2Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
import time

APPIUM_SERVER_URL = "http://127.0.0.1:4723"  # or http://127.0.0.1:4723/wd/hub if your server shows that


def create_driver():
    # These capabilities are for your real device + Merlin.
    caps = {
        "platformName": "Android",
        "appium:automationName": "UiAutomator2",
        "appium:deviceName": "R3CRB0F4V1B",
        "appium:udid": "R3CRB0F4V1B",

        # Merlin package; we assume Merlin is already open.
        "appium:appPackage": "com.labs.merlinbirdid.app",
        # You can keep or remove appActivity; since you open the app manually,
        # it just helps Appium know which app we care about.
        "appium:appActivity": "edu.cornell.birds.merlin.home.IdentifyActivity",

        "appium:noReset": True,
        "appium:newCommandTimeout": 300,
    }

    options = UiAutomator2Options().load_capabilities(caps)
    driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
    return driver


def wait_for_text_contains(driver, text, timeout=15):
    ui = f'new UiSelector().textContains("{text}")'
    return WebDriverWait(driver, timeout).until(
        EC.presence_of_element_located(
            (AppiumBy.ANDROID_UIAUTOMATOR, ui)
        )
    )

def w3c_tap(driver, x, y):
    finger = PointerInput("touch", "finger1")
    actions = ActionBuilder(driver, mouse=finger)

    # Move to (x,y)
    actions.pointer_action.move_to_location(x, y)

    # Touch down
    actions.pointer_action.pointer_down()

    # Touch up
    actions.pointer_action.pointer_up()

    # Perform the action sequence
    actions.perform()

def result_contains_bird(driver, bird_name):
    print(f"\n🔍 Looking for bird: {bird_name}")

    # Find all text elements currently on screen
    elements = driver.find_elements(AppiumBy.XPATH, "//*[@text]")
    visible_text = []

    for el in elements:
        try:
            txt = el.get_attribute("text").strip()
            if txt:
                visible_text.append(txt)
        except:
            pass

    print("Visible result items:")
    for t in visible_text:
        print(" •", t)

    # Case-insensitive match
    for t in visible_text:
        if bird_name.lower() in t.lower():
            print(f"\n✅ FOUND MATCH: {t}\n")
            return True

    print(f"\nNO MATCH for '{bird_name}' on this screen.\n")
    return False

def test_photo_id_flow():
    # PRECONDITION (manual):
    #   Merlin Bird ID is already open on the phone and showing the home screen.
    driver = create_driver()

    try:
        time.sleep(1.5)
        print(" Connected to device. Assuming Merlin is already open on the home screen.")

        # STEP 1: Find and tap the "Photo ID" button.
        try:
            photo_id_btn = wait_for_text_contains(driver, "Photo ID", timeout=15)
            print(" Found 'Photo ID' button.")
        except TimeoutException:
            print("Could not find 'Photo ID' on the current screen.")
            return

        photo_id_btn.click()
        print("Tapped 'Photo ID'.")
        time.sleep(1.5)

        try:
            photo_choose_btn = wait_for_text_contains(driver, "Choose photo", timeout=15)
            print("Found 'Choose photo' button.")
        except TimeoutException:
            print("Could not find 'Choose photo' on the current screen.")
            return
        
        photo_choose_btn.click()
        print("Tapped 'Choose photo'.")
        time.sleep(1.5)
       # STEP 3: Tap the first image in the gallery
        count = 7
        while True:
            xpath_expr = f"(//android.widget.ImageView)[{count}]"
            try:
                first_image = WebDriverWait(driver, 15).until(EC.presence_of_element_located((AppiumBy.XPATH,
                xpath_expr)))
                first_image.click()
                print("Tapped first image in gallery.")
            except TimeoutException:
                print(" Could not find any image in the gallery.")
                return
            try:
                next_btn = wait_for_text_contains(driver, "Next", timeout=5)
                print("Found 'Next' button.")
                next_btn.click()
                print("Tapped 'Next'.")
                time.sleep(1.5)
                break
            except TimeoutException:
                print("Could not find 'Next' on the current screen.")
                count += 1
                driver.back()
        
        try:
            identify_btn = wait_for_text_contains(driver, "Identify", timeout=15)
            print("Found 'Identify' button.")
            identify_btn.click()
            print("Tapped 'Identify'.")
            time.sleep(3)
        except TimeoutException:
            print("Could not find 'Identify' on the current screen.")
            return
       
        size = driver.get_window_size()
        width = size["width"]
        # X is ~50px from right, so button is ~120px from right
        tap_x = width - 150
        tap_y = 150  # adjust based on your screen density
        w3c_tap(driver, tap_x, tap_y)
        print("Tape result box")

        time.sleep(2)
        if result_contains_bird(driver, "American Flamingo"):
            print("Test passed: bird found")
        else:
            print("Test FAILED: bird not found")
        tap_x = size["width"] - 50
        tap_y = 150
        w3c_tap(driver, tap_x, tap_y)
        print("exiting ending page")
        

    finally:
        print("Ending session.")
        driver.quit()
    

if __name__ == "__main__":
    test_photo_id_flow()
