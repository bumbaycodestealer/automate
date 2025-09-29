#main.py
from camoufox import DefaultAddons
from playwright.async_api import async_playwright
from Locators import GoogleLocators
#from playwright_stealth import stealth_async
from Pages import (GooglePage, BingPage, BingPageWindow)
from filepicker import ExcelSheet
import logging
from datetime import datetime
import configparser
import asyncio
import traceback
import random
from camoufox.async_api import AsyncCamoufox
import pygetwindow as gw
import pandas as pd

config = configparser.ConfigParser()
config.read('separatedlinkparacool.ini')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_execution.log'),
        logging.StreamHandler()
    ]
)

async def scrape_google_trends(output_file='google_trends5.xlsx', target_count=100):
    """
    Asynchronously scrapes trending topics from Google Trends and saves them to an Excel file.
    Only extracts the title/topic name from the 2nd td in each row.

    Args:
        output_file (str): Path to the output Excel file. Default is 'google_trends.xlsx'.
        target_count (int): Number of trending topics to scrape. Default is 100.

    Returns:
        bool: True if scraping was successful, False otherwise.
    """
    print("Starting Google Trends scraper (async version - title only)...")

    async with async_playwright() as p:
        # Launch browser with headed mode for debugging
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        try:

            await page.goto('https://trends.google.com/trending?geo=PH&hours=168')

            await page.wait_for_selector('table.enOdEe-wZVHld-zg7Cn')

            await asyncio.sleep(2)

            trends_data = []
            current_count = 0
            page_num = 1

            while current_count < target_count:
                print(f"Scraping page {page_num}...")

                # Get all rows in the current page
                rows = await page.query_selector_all('tr.enOdEe-wZVHld-xMbwt')

                if not rows:
                    print("No rows found on this page. HTML structure may have changed.")
                    # Print the current page HTML for debugging
                    html = await page.content()
                    print(f"Page HTML: {html[:500]}...")  # Print first 500 chars for debugging
                    break

                for row in rows:
                    if current_count >= target_count:
                        break

                    try:
                        tds = await row.query_selector_all('td')
                        if len(tds) >= 2:
                            second_td = tds[1]
                            title = await second_td.inner_text()
                            trends_data.append({
                                'Rank': current_count + 1,
                                'Topic': title.strip()
                            })

                            current_count += 1
                            print(f"Scraped #{current_count}: {title.strip()}")
                        else:
                            print(f"Row doesn't have enough td elements. Found: {len(tds)}")
                    except Exception as e:
                        print(f"Error extracting row data: {e}")
                        continue
                if current_count >= target_count:
                    break
                try:
                    bingpage = BingPage(page)
                    googlelocator = GoogleLocators()
                    next_button = await page.query_selector(googlelocator.GOOGLE_TREND_NEXT)
                    #next_button = page.locator(googlelocator.GOOGLE_TREND_NEXT)
                    if next_button:
                        await next_button.click()
                        await asyncio.sleep(2)
                        page_num += 1
                    else:
                        print("No next page button found")
                        break
                except Exception as e:
                    print(f"Error navigating to next page: {e}")
                    break

            # Create DataFrame and save to Excel
            if trends_data:
                df = pd.DataFrame(trends_data)
                df.to_excel(output_file, index=False)
                print(f"Successfully scraped {len(trends_data)} trending topics and saved to {output_file}")

                # Print the first 5 entries for verification
                print("\nFirst 5 entries:")
                for i in range(min(5, len(trends_data))):
                    print(f"{trends_data[i]['Rank']}. {trends_data[i]['Topic']}")

                # Close browser
                await browser.close()
                return True
            else:
                print("No trending topics found")
                await browser.close()
                return False

        except Exception as e:
            print(f"An error occurred: {e}")
            await browser.close()
            return False


async def camoufox_docx():
    try:
        # Initialize Camoufox browser with stealth settings
        async with AsyncCamoufox(
            headless = False,
            window=(1366, 768),
            exclude_addons=[DefaultAddons.UBO],
            os='windows',

        ) as browser:

            # Define your account credentials with conditional operations

            '''
            things to do determine only include three thigns: login, rewards, searches
            numberofsearches is optional and only needed if you want to limit the number of searches.
            i usually use this for new accounts as they are limited to 10 searches a day
            
            NOTE: currently rewards is buggy and may not work properly. you can disable it if you want.
            
            login is for automatically logging in the account
            rewards is for completing the daily rewards (the 3 daily +10)
            searches is for performing searches
            '''
            accounts = [
                {'email': 'username@username.com', 'password': 'pa55w0rd',
                 'thingstodo': ['login', 'rewards', 'searches'], 'numberofsearches': 29},
            ]

            # Create multiple pages for each account
            pages = []
            bing_pages = []

            for i in range(len(accounts)):
                page = await browser.new_page()

                # Navigate to Bing
                await page.goto('https://www.bing.com', timeout=90000)
                pages.append(page)
                bing_page = BingPage(page)
                bing_pages.append(bing_page)

            #i put breakpoint here to check if all pages are loaded correctly
            print("Starting conditional login process...")
            for i, account in enumerate(accounts):
                if 'login' in account.get('thingstodo', []):
                    try:
                        print(f"Logging in account {i + 1}: {account['email']}")

                        await bing_pages[i].click_profile_icon_human_like()
                        await asyncio.sleep(random.uniform(2, 5))

                        await bing_pages[i].bing_log_in_human_like(account['email'], account['password'])
                        await asyncio.sleep(random.uniform(3, 8))

                        print(f"Successfully logged in account {i + 1}")

                    except Exception as e:
                        print(f"Failed to login account {i + 1} ({account['email']}): {e}")
                else:
                    print(f"Skipping login for account {i + 1}: {account['email']}")

            print("Conditional login process completed")

            # Conditional rewards completion
            print("Starting conditional rewards completion...")
            for i, account in enumerate(accounts):
                if 'rewards' in account.get('thingstodo', []):
                    try:
                        print(f"Completing rewards for account {i + 1}: {account['email']}")
                        await bing_pages[i].complete_rewards_human_like()
                        print(f"Successfully completed rewards for account {i + 1}")
                    except Exception as e:
                        print(f"Failed to complete rewards for account {i + 1}: {e}")
                else:
                    print(f"Skipping rewards for account {i + 1}: {account['email']}")

            search_accounts = [i for i, account in enumerate(accounts) if 'searches' in account.get('thingstodo', [])]

            if search_accounts:
                print("Loading Excel files for search operations...")
                filepicker = ExcelSheet()
                excel_files = [
                    'google_trends4.xlsx',
                    'google_trends.xlsx',
                    'google_trends2.xlsx',
                    'google_trends3.xlsx',
                    'google_trends5.xlsx',
                ]

                hotdogs = []
                for file_path in excel_files:
                    data = filepicker.process_excel_file(file_path=file_path)
                    hotdogs.append(data.values)

                print("Starting conditional search operations...")
                search_offset = 7
                for i in range(1, 30):
                    print(f"Search round {i}")

                    await asyncio.sleep(random.uniform(2, 8))

                    if i <= 29:
                        search_indices = [idx for idx, account in enumerate(accounts)
                                          if 'searches' in account.get('thingstodo', []) and account.get(
                                'numberofsearches', 999) > i]

                        random.shuffle(search_indices)

                        for j in search_indices:
                            if j != search_indices[0]:
                                await asyncio.sleep(random.uniform(3, 12))

                            query = hotdogs[j][search_offset+i][1]
                            # Add retry logic for failed searches
                            max_retries = 5
                            for retry in range(max_retries):
                                try:
                                    await bing_pages[j].perform_search_human_like(query)
                                    break
                                except Exception as search_error:
                                    if retry == max_retries - 1:
                                        raise search_error
                                    print(f"Search retry {retry + 1} for account {j + 1}")
                                    camoufox_windows = gw.getWindowsWithTitle("Camoufox")
                                    for window in camoufox_windows:
                                        window.restore()
                                        window.show()
                                        window.activate()
                                    await asyncio.sleep(random.uniform(3, 5))
                                    for window in camoufox_windows:
                                        window.minimize()

                    base_sleep = random.randint(300, 360)
                    variation = random.uniform(-20, 30)

                    if random.random() < 0.1:
                        variation += random.randint(60, 120)

                    sleep_time = max(300, int(base_sleep + variation))
                    print(f"Sleeping for {sleep_time:.1f} seconds")
                    await asyncio.sleep(sleep_time)

            # Final rewards completion (conditional)
            print("Starting final conditional rewards completion...")
            for i, account in enumerate(accounts):
                if 'rewards' in account.get('thingstodo', []):
                    try:
                        await bing_pages[i].complete_rewards()
                        print(f"Final rewards completed for account {i + 1}")
                    except Exception as e:
                        print(f"Failed final rewards for account {i + 1}: {e}")

            # Keep pages open for a bit before closing
            await asyncio.sleep(5)

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    #asyncio.run(scrape_google_trends())
    #asyncio.run(bing_searches())
    #asyncio.run(bing_exploit())
    #asyncio.run(login_and_bing_searches())
    #asyncio.run(simultaneous_bing_searches())
    #asyncio.run(bing_offers())
    #asyncio.run(simultaneous_bing_offers())
    #asyncio.run(simultaneous_bing_searches_offers())
    #asyncio.run(simultaneous_bing_searches_offers_loop())
    #asyncio.run(simultaneous_bing_searches_offers_loop_stealth())
    #asyncio.run(loginv2())
    #asyncio.run(simultaneous_bing_searches_offers_loop_stealth_login())
    #asyncio.run(simultaneous_bing_searches_offers_loop_stealth_login_flexible())
    #asyncio.run(simultaneous_bing_searches_offers_loop_stealther_login_flexible())
    #asyncio.run(simultaneous_bing_searches_offers_loop_stealther_login_flexible_camoufox())
    #asyncio.run(bing_searches_offers_login_flaresolverr())
    #asyncio.run(flexible_camoufox())
    #asyncio.run(camoufox_pygetwindow2())
    asyncio.run(camoufox_docx())

