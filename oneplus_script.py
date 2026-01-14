# This script is a modified version for running inside a Docker container.
# It uses "headless" mode and is configured to use a persistent user profile
# to maintain login sessions between runs.

import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# --- CONFIGURATION ---
WEBSITE_URL = "https://www.oneplus.in/diwali-2025"
# ELEMENT_XPATH = "/html/body/main/div/div/div[11]/div/div/section/div[1]/div/div[2]/div/div[2]/div[2]/div[5]/div[2]"
ELEMENT_XPATH = "/html/body/main/div/div/div[9]/div/div/section/div[1]/div/div[2]/div/div[2]/div[2]/div[5]/div[2]"
# Example XPath for "More information..."
# ELEMENT_XPATH = "//div[@class='content']/div[contains(@class,'nine-grid-head')][5]"
#POP_UP_XPATH = "/html/body/div[8]/div/div/div[2]" #/html/body/div[8]
# COMPLETED_XPATH = "/html/body/main/div/div/div[11]/div/div/section/div[2]/div/div[2]/div[1]"
COMPLETED_XPATH = "/html/body/main/div/div/div[9]/div/div/section/div[2]/div/div[2]/div[1]"
def cleanup_processes():
    """Kills any lingering Chrome and Chromedriver processes."""
    print("Running cleanup... Killing old Chrome processes.")
    os.system("pkill -f -9 'chrome'")
    os.system("pkill -f -9 'chromedriver'")
    time.sleep(2) # Give a moment for processes to terminate


def main():
    """
    Main function to perform the browser automation in headless mode.
    """
    cleanup_processes()
    # --- DOCKER CONFIGURATION ---
    # These options are crucial for running Chrome in a containerized environment.
    chrome_options = webdriver.ChromeOptions()

    # --- IMPORTANT ---
    # To use a cached login session, we tell Chrome to use a specific profile directory.
    # This directory must be mounted as a volume in your Docker command.
    # The script will run headless, but it will load the cookies and session data
    # from this profile, so it will already be logged in.
    
    chrome_options.add_argument("--user-data-dir=/app/chrome_profile")
    
    chrome_options.add_argument("--headless")  # The browser still runs headlessly inside the container.
    chrome_options.add_argument("--no-sandbox") # Required for running as root in Docker.
    chrome_options.add_argument("--disable-dev-shm-usage") # Overcomes limited resource problems.
    chrome_options.add_argument("--window-size=1920,1080") # Set a window size.

    driver = None
    try:
        print("Initializing headless Chrome driver with user profile...")
        driver = webdriver.Chrome(options=chrome_options)

        # Set a longer timeout for page loads to prevent connection errors
        driver.set_page_load_timeout(60)
        
        print(f"Opening: {WEBSITE_URL}")
        driver.get(WEBSITE_URL)
        print(f"Page title: {driver.title}")

        print("Checking for Completed 3/3")
        completed_task = driver.find_element(By.XPATH,COMPLETED_XPATH)
        print(f"Div found by class: {completed_task.text}")
        print(f"Div found by class: {completed_task}")

        wait = WebDriverWait(driver, 30) #30S

        # 1. Find and click the "spin" button
        print("Waiting for the 'spin' button...")
        target_element = wait.until(
            EC.element_to_be_clickable((By.XPATH, ELEMENT_XPATH))
        )
        
        print("Found the element. Clicking now...")
        target_element.click()

        element_html = target_element.get_attribute('outerHTML')
        print("\n--- Click Info ---")
        print(element_html)
        print("---------------------------\n")

        # 2. Wait for the new content to load and get the first question
        # print("Waiting for the pop up to update...")
        # completed_task = wait.until(
        #     EC.presence_of_element_located((By.XPATH, POP_UP_XPATH))
        # )
        

         # 3. Get and print the HTML of the first question
        # element_html_2 = completed_task.get_attribute('outerHTML')
        # print("\n****** POP UP Info ****")
        # print(element_html_2)
        # print("************************\n")
        
        print("Task complete.")
        
        print("Click successful. Task complete.")
        # We don't need to sleep here unless the next page needs time to process.

    except TimeoutException:
        print(f"Error: Timed out waiting for the element.")
        print(f"XPath used: {ELEMENT_XPATH}")
    except NoSuchElementException:
        print(f"Error: Could not find the element on the page.")
        print(f"XPath used: {ELEMENT_XPATH}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        if driver:
            print("Closing the browser.")
            print("============================================END====================================================")
            driver.quit()

if __name__ == "__main__":
    main()
