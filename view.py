import time
import random
import os
from fake_useragent import UserAgent
from selenium_stealth import stealth
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains

def get_random_user_agent():
    """Generate a random user agent."""
    try:
        ua = UserAgent()
        return ua.random
    except:
        # Fallback if fake_useragent fails
        return "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

def create_driver(proxy=None):
    """Create a WebDriver instance with stealth settings and optional proxy."""
    options = Options()
    
    # --- TERMUX SPECIAL SETTINGS ---
    # 1. Chromium Browser ka Path
    options.binary_location = "/data/data/com.termux/files/usr/bin/chromium"
    
    # 2. Phone settings (No sandbox, No screen)
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--headless") # Screen nahi khulegi (Background me chalega)
    options.add_argument(f"--user-agent={get_random_user_agent()}")
    
    if proxy:
        options.add_argument(f'--proxy-server=http://{proxy}')
    
    # 3. Driver ka Path (Termux me yaha hota hai)
    driver_path = "/data/data/com.termux/files/usr/bin/chromedriver"
    
    # Check agar driver install nahi hai
    if not os.path.exists(driver_path):
        print("\n[ERROR] Chromedriver nahi mila!")
        print("Please run this command: pkg install chromium\n")
        exit()

    service = Service(driver_path)
    
    try:
        driver = webdriver.Chrome(service=service, options=options)
    except Exception as e:
        print(f"Driver Error: {e}")
        raise e
    
    # Apply stealth mode
    stealth(driver,
            languages=["en-US", "en"],
            vendor="Google Inc.",
            platform="Win32",
            webgl_vendor="Intel Inc.",
            renderer="Intel Iris OpenGL Engine",
            fix_hairline=True)
    
    return driver

def load_session(url, proxy=None):
    """Load a YouTube session using the specified proxy."""
    driver = None
    try:
        driver = create_driver(proxy)
        print(f"Opening YouTube... Proxy: {proxy if proxy else 'Direct'}")
        driver.get(url)
        
        # Thoda scroll karega taki human lage
        try:
            action = ActionChains(driver)
            action.move_by_offset(0, 100).click().perform()
        except:
            pass 

        # Video dekhne ka time
        watch_time = random.uniform(10, 30)
        print(f"Watching for {int(watch_time)} seconds...")
        time.sleep(watch_time)
        
        print("View Success!")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if driver:
            driver.quit()

def load_proxies(file_path):
    """Load proxies from a file."""
    try:
        with open(file_path, 'r') as file:
            proxies = [line.strip() for line in file if line.strip()]
        if not proxies:
            return []
        return proxies
    except FileNotFoundError:
        return []

if __name__ == "__main__":
    print("--- YOUTUBE VIEW BOT (TERMUX EDITION) ---")
    
    youtube_url = input("Enter YouTube URL: ").strip()
    # Default values agar user enter na kare
    try:
        refresh_rate = float(input("Refresh rate (seconds) [Default 5]: ") or 5)
        view_count = int(input("Total Views needed [Default 10]: ") or 10)
    except ValueError:
        refresh_rate = 5
        view_count = 10

    # Proxies check
    proxy_file = './proxies.txt'
    proxies = load_proxies(proxy_file)
    use_proxies = bool(proxies)
    
    if use_proxies:
        print(f"Loaded {len(proxies)} proxies.")
    else:
        print("No proxies found (proxies.txt). Running direct (Not Safe for many views).")
    
    print("Starting...")
    counter = 0
    while counter < view_count:
        proxy = random.choice(proxies) if use_proxies else None
        print(f"\nView {counter + 1}/{view_count}")
        load_session(youtube_url, proxy)
        counter += 1
        time.sleep(refresh_rate)
    
    print("\nTask Completed.")
