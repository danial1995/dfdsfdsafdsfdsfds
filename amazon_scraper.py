import argparse
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.action_chains import ActionChains

def scrape_amazon(product_name):
    """
    Scrapes the first 100 product listings for a given product on Amazon.

    NOTE: This script may be blocked by Amazon's CAPTCHA. If the script fails,
    it is likely due to this issue. More advanced techniques, such as using
    residential proxies or a CAPTCHA-solving service, may be required for
    reliable scraping.

    Args:
        product_name (str): The name of the product to search for.

    Returns:
        list: A list of dictionaries, where each dictionary represents a product
              and contains the 'price' and 'image_url'.
    """
    from selenium.common.exceptions import TimeoutException
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")


    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get("https://www.amazon.com")

    try:
        # Wait for the page to load and handle the "Continue shopping" button
        wait = WebDriverWait(driver, 10)
        continue_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='Continue shopping']")))

        # Add random delays and mouse movements to the click
        action = ActionChains(driver)
        action.move_to_element(continue_button)
        time.sleep(random.uniform(0.5, 1.5))
        action.click()
        action.perform()

        # Wait for the search box to be present and then search for the product
        search_box = wait.until(EC.presence_of_element_located((By.ID, "twotabsearchtextbox")))
        search_box.send_keys(product_name)
        search_box.send_keys(Keys.RETURN)
    except TimeoutException:
         # If the continue button is not found, we assume we are on the main page
        try:
            wait = WebDriverWait(driver, 10)
            search_box = wait.until(EC.presence_of_element_located((By.ID, "twotabsearchtextbox")))
            search_box.send_keys(product_name)
            search_box.send_keys(Keys.RETURN)
        except TimeoutException:
            print("Failed to find the search box. Saving screenshot to amazon_error.png")
            driver.save_screenshot("amazon_error.png")
            driver.quit()
            return []
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        print("Saving screenshot to amazon_error.png")
        driver.save_screenshot("amazon_error.png")
        driver.quit()
        return []

    products = []
    while len(products) < 100:
        # Wait for the search results to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, ".s-result-item"))
        )

        results = driver.find_elements(By.CSS_SELECTOR, ".s-result-item")

        for item in results:
            if len(products) >= 100:
                break

            try:
                price_element = item.find_element(By.CSS_SELECTOR, ".a-price .a-offscreen")
                price = price_element.get_attribute("textContent")
            except:
                price = "N/A"

            try:
                image_element = item.find_element(By.CSS_SELECTOR, ".s-image")
                image_url = image_element.get_attribute("src")
            except:
                image_url = "N/A"

            if price != "N/A" and image_url != "N/A":
                products.append({"price": price, "image_url": image_url})

        if len(products) < 100:
            try:
                next_button = driver.find_element(By.CSS_SELECTOR, ".s-pagination-item.s-pagination-next")
                next_button.click()
                time.sleep(2)  # Wait for the next page to load
            except:
                break  # No next page

    driver.quit()
    return products

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape Amazon for product information.")
    parser.add_argument("product", help="The product to search for on Amazon.")
    args = parser.parse_args()

    print(f"Scraping Amazon for: {args.product}")
    scraped_data = scrape_amazon(args.product)

    if scraped_data:
        print(f"Scraped {len(scraped_data)} items:")
        for item in scraped_data:
            print(f"  Price: {item['price']}, Image URL: {item['image_url']}")
    else:
        print("No data was scraped. This could be due to an error or no results found.")