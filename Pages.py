# pages.py
#from token import ASYNC

import numpy as np
from playwright.async_api import Page
from Locators import GoogleLocators, LoginPageLocators, BingLocators
import configparser
import logging
import re
import random
from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
import time
import random
import inspect
import datetime
import asyncio
import pygetwindow as gw

class BasePage:
    def __init__(self, page: Page):
        self.page = page
        self.config = configparser.ConfigParser()
        self.config.read('separatedlink.ini')

    async def navigate_to(self, url):
        await self.page.goto(url)
        await self.page.wait_for_load_state('networkidle')

    async def take_screenshot(self, filename=None):
        if filename is None:
            # Get the name of the calling function
            caller_frame = inspect.currentframe().f_back
            caller_function_name = caller_frame.f_code.co_name
            current_time = datetime.datetime.now().strftime("%m-%d-%Y-%H:%M:%S")
            filename = f"{caller_function_name}_{current_time}.png"
        await self.page.screenshot(path=filename)
        return filename

    async def hourtomin(self,hour):
        b = hour.split(':')
        c = int(b[0]) * 60 + int(b[1])
        return c
    async def bounded_screenshot(self, selected_element):
        search_input = await self.page.wait_for_selector(selected_element, timeout=10)
        box = await search_input.bounding_box()
        await self.page.screenshot(
            path='selected_element.png',
            clip={
                'x': box['x'] - box['width']/2,
                'y': box['y'] - box['height']/2,
                'width': 2 * box['width'],
                'height': 2 * box['height']
            }
        )

    async def timed_wait_for_selector_with_fallbacks(self, selectors, timeout=5, state="visible"):
        last_error = None
        for selector in selectors:
            try:
                element = await self.page.wait_for_selector(selector,timeout=timeout,state=state)
                logging.info(f"This is the selector used: {selector}")
                return element
            except TimeoutError as e:
                # Store the error and try the next selector
                last_error = e
        # If we've tried all selectors and none worked, raise an exception
        raise TimeoutError(f"Failed to find element with any of the provided selectors. Last error: {last_error}")

    async def human_like_scroll_to_element(self, selector):
        """Gradually scroll to bring element into view"""
        element = self.page.locator(selector)

        # Check if element is already visible
        is_visible = await element.is_visible()
        if is_visible:
            bbox = await element.bounding_box()
            if bbox and bbox['y'] > 100:  # If not near top, scroll to it
                await self.page.evaluate(f"""
                    document.querySelector('{selector}').scrollIntoView({{
                        behavior: 'smooth',
                        block: 'center'
                    }})
                """)
                # Wait for smooth scroll to complete
                await asyncio.sleep(random.uniform(1, 2))

class GooglePage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.locators = GoogleLocators()

    async def search_for(self, query):
        await self.page.fill(self.locators.SEARCH_BOX, query)
        await self.page.keyboard.press('Enter')
        await self.page.wait_for_load_state('networkidle')

    async def go_to_images(self):
        await self.page.click(self.locators.IMAGES_TAB)
        await self.page.wait_for_load_state('networkidle')

    async def click_first_image(self):
        await self.page.click(self.locators.FIRST_IMAGE)
        await self.page.wait_for_load_state('networkidle')

    async def get_first_image_url(self):
        return await self.page.get_attribute(self.locators.FIRST_IMAGE_LINK, 'href')
#
class BingPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.locators = BingLocators()

    async def search_for(self, query):
        await self.page.fill(self.locators.SEARCH_BOX, query)
        await self.page.keyboard.press('Enter')
        await self.page.wait_for_load_state('networkidle')
    async def go_to_images(self):
        await self.page.wait_for_load_state('networkidle')
    async def click_first_image(self):
        await self.page.click(self.locators.FIRST_IMAGE)
        await self.page.wait_for_load_state('networkidle')
    async def get_first_image_url(self):
        return await self.page.get_attribute(self.locators.FIRST_IMAGE_LINK, 'href')

    async def click_profile_icon(self):
        try:
            await self.page.click(self.locators.PROFILE_ICON)
        except:
            await self.take_screenshot()

    async def click_sign_in(self):
        await self.page.click(self.locators.MAIN_SIGN_IN)

    async def bing_log_in(self, username, password):
        await self.page.wait_for_selector(self.locators.INPUT_EMAIL)
        await self.page.fill(self.locators.INPUT_EMAIL, username)
        await self.page.click(self.locators.LOGIN_NEXT_BUTTON)
        await self.page.wait_for_selector(self.locators.INPUT_PASSWORD)
        await self.page.fill(self.locators.INPUT_PASSWORD, password)
        await self.page.click(self.locators.LOGIN_NEXT_BUTTON)
        await self.page.click(self.locators.LOGIN_NEXT_BUTTON)

    async def perform_search(self, query):
        await self.page.wait_for_selector(self.locators.SEARCH_BOX)
        await self.page.fill(self.locators.SEARCH_BOX, query)
        #await self.fill_human(self.locators.SEARCH_BOX, query)
        #await self.page.click(self.locators.SEARCH_BUTTON)
        await self.page.press(self.locators.SEARCH_BOX, "Enter")
        time.sleep(1)

    async def click_rewards_card(self):
        await self.page.wait_for_selector(self.locators.REWARD_CARD)
        await self.page.click(self.locators.REWARD_CARD)

    async def click_offers(self,frame_used):
        print(frame_used)
        await frame_used.wait_for_selector(self.locators.INCOMPLETE_OFFERS)
        await frame_used.click(self.locators.INCOMPLETE_OFFERS)

    async def get_frame_needed(self):
        try:
            for i in range(5):
                frames = self.page.frames
                print(frames)
                frames_checked = []
                for frame in frames:
                    print(frame)
                    if frame not in frames_checked:
                        try:
                            if frame.is_detached():
                                continue
                            # Use wait_for with short timeout instead of count()
                            await frame.locator(self.locators.INCOMPLETE_OFFERS).first.wait_for(timeout=1000)
                            return frame
                        except TimeoutError:
                            # Element not found in this frame, continue
                            continue
                        except Exception as frame_error:
                            print(f"Frame error: {frame_error}")
                            continue
                        finally:
                            frames_checked.append(frame.url)
            return None
        except Exception as e:
            print(e)
            return None


    async def complete_rewards(self):
        for i in range(3):
            print(i)
            await self.click_rewards_card()
            frame = await self.get_frame_needed()
            await self.click_offers(frame)
            time.sleep(random.randint(70, 100))

    async def complete_rewards_human_like(self):
        for i in range(3):
            print(i)

            # Add random delay between iterations
            await asyncio.sleep(random.uniform(2, 5))

            await self.click_rewards_card_human_like()
            frame = await self.get_frame_needed()
            await self.click_offers_human_like(frame)

            # Vary the sleep time more naturally
            sleep_time = random.uniform(-5, 5)#random.randint(70, 100) +
            await asyncio.sleep(sleep_time)

    async def click_rewards_card_human_like(self):
        await self.page.wait_for_selector(self.locators.REWARD_CARD)

        # Random delay before interaction
        await asyncio.sleep(random.uniform(0.5, 2.0))

        # Scroll element into view gradually
        await self.human_like_scroll_to_element(self.locators.REWARD_CARD)

        # Brief pause as if reading/deciding
        await asyncio.sleep(random.uniform(0.3, 1.0))

        # Hover first, then click
        await self.page.locator(self.locators.REWARD_CARD).hover()
        await asyncio.sleep(random.uniform(0.1, 0.3))
        await self.page.click(self.locators.REWARD_CARD)

    async def click_offers_human_like(self, frame_used):
        if not frame_used:
            return

        print(frame_used)
        await frame_used.wait_for_selector(self.locators.INCOMPLETE_OFFERS)

        # Add human-like delays
        await asyncio.sleep(random.uniform(1.0, 3.0))

        # Hover before clicking
        await frame_used.locator(self.locators.INCOMPLETE_OFFERS).hover()
        await asyncio.sleep(random.uniform(0.2, 0.5))
        await frame_used.click(self.locators.INCOMPLETE_OFFERS)

    async def fill_human(self, locator, text):
        search = ''
        for t in text:
            search = search + t
            await self.page.fill(self.locators.SEARCH_BOX, search)
            time.sleep(random.randint(1,3)/10)

    async def perform_search_human_like(self, query):
        """Human-like search with realistic typing and interaction patterns"""

        await self.page.wait_for_selector(self.locators.SEARCH_BOX)

        # Random delay before starting (thinking time)
        await asyncio.sleep(random.uniform(0.5, 2.5))

        # Clear search box first (human-like behavior)
        await self.page.click(self.locators.SEARCH_BOX, force=True)
        await asyncio.sleep(random.uniform(0.1, 0.3))

        # Select all and clear (Ctrl+A, Delete)
        await self.page.press(self.locators.SEARCH_BOX, "Control+a")
        await asyncio.sleep(random.uniform(0.05, 0.15))
        await self.page.press(self.locators.SEARCH_BOX, "Delete")

        # Brief pause before typing
        await asyncio.sleep(random.uniform(0.2, 0.8))

        # Type with human-like speed and occasional pauses
        await self.type_like_human(self.locators.SEARCH_BOX, query)

        # Random pause before submitting (reading/reviewing)
        await asyncio.sleep(random.uniform(0.5, 2.0))

        # Randomly choose between Enter and clicking search button
        if random.random() < 0.7:  # 70% chance to use Enter
            await self.page.press(self.locators.SEARCH_BOX, "Enter")
        else:
            # Click search button instead
            try:
                await self.page.click(self.locators.SEARCH_BUTTON)
            except:
                # Fallback to Enter if button not found
                await self.page.press(self.locators.SEARCH_BOX, "Enter")

        # Wait for search results with random delay
        await asyncio.sleep(random.uniform(1.5, 4.0))

    async def type_like_human(self, selector, text):
        """Type text with human-like speed and occasional mistakes"""

        # Base typing speed (characters per second)
        base_speed = random.uniform(2.5, 4.5)  # 2.5-4.5 chars/sec

        for i, char in enumerate(text):
            # Random variation in typing speed
            char_delay = (1.0 / base_speed) + random.uniform(-0.1, 0.2)
            char_delay = max(0.05, char_delay)  # Minimum delay

            # Occasionally pause longer (thinking, looking at keyboard)
            if random.random() < 0.08:  # 8% chance
                await asyncio.sleep(random.uniform(0.3, 1.2))

            # Rare typo simulation (very conservative)
            if random.random() < 0.02 and i > 0:  # 2% chance, not on first char
                # Type wrong character then backspace
                wrong_chars = 'qwertyuiopasdfghjklzxcvbnm'
                wrong_char = random.choice(wrong_chars)
                await self.page.type(selector, wrong_char, delay=char_delay * 1000)
                await asyncio.sleep(random.uniform(0.2, 0.5))  # Realize mistake
                await self.page.press(selector, "Backspace")
                await asyncio.sleep(random.uniform(0.1, 0.3))

            # Type the actual character
            await self.page.type(selector, char, delay=char_delay * 1000)

            # Occasional pause at word boundaries
            if char == ' ' and random.random() < 0.3:  # 30% chance at spaces
                await asyncio.sleep(random.uniform(0.1, 0.4))

    async def click_profile_icon_human_like(self):
        """Human-like profile icon clicking with realistic delays"""
        try:
            await asyncio.sleep(random.uniform(0.5, 1.5))

            await self.page.wait_for_selector(self.locators.PROFILE_ICON)
            await self.page.hover(self.locators.PROFILE_ICON)
            await asyncio.sleep(random.uniform(0.2, 0.6))

            await self.page.click(self.locators.PROFILE_ICON, force=True)

            await asyncio.sleep(random.uniform(0.8, 2.0))

        except Exception as e:
            print(f"Error clicking profile icon: {e}")
            await self.take_screenshot()

    async def bing_log_in_human_like(self, username, password):
        # Wait for email input and add human delay
        await self.page.wait_for_selector(self.locators.INPUT_EMAIL)
        await asyncio.sleep(random.uniform(0.5, 1.2))

        # Click on email field (focus)
        await self.page.click(self.locators.INPUT_EMAIL, force=True)
        await asyncio.sleep(random.uniform(0.2, 0.5))

        # Clear field if needed (human-like)
        await self.page.press(self.locators.INPUT_EMAIL, "Control+a")
        await asyncio.sleep(random.uniform(0.05, 0.15))

        # Type email with human-like behavior
        await self.type_like_human(self.locators.INPUT_EMAIL, username)

        # Brief pause before proceeding (reviewing what was typed)
        await asyncio.sleep(random.uniform(0.8, 2.0))

        # Randomly choose between Enter or clicking Next button (70% Enter)
        if random.random() < 0.7:
            await self.page.press(self.locators.INPUT_EMAIL, "Enter")
        else:
            await self.page.click(self.locators.LOGIN_NEXT_BUTTON, force=True)

        # Wait for password field transition
        await self.page.wait_for_selector(self.locators.INPUT_PASSWORD)
        await asyncio.sleep(random.uniform(1.0, 2.5))

        # Click on password field
        await self.page.click(self.locators.INPUT_PASSWORD, force=True)
        await asyncio.sleep(random.uniform(0.2, 0.6))

        # Type password with human-like behavior
        await self.type_like_human(self.locators.INPUT_PASSWORD, password)

        # Pause before submitting (double-checking password)
        await asyncio.sleep(random.uniform(1.0, 2.8))

        # Submit password - again randomly choose method
        if random.random() < 0.7:
            await self.page.press(self.locators.INPUT_PASSWORD, "Enter")
        else:
            await self.page.click(self.locators.LOGIN_NEXT_BUTTON, force=True)

        # Wait for any additional prompts/2FA/stay signed in
        await asyncio.sleep(random.uniform(2.0, 4.0))

        # Handle the final "Stay signed in?" or similar prompt
        try:
            # Wait a bit to see if the button appears
            await self.page.wait_for_selector(self.locators.LOGIN_NEXT_BUTTON, timeout=3000)
            await asyncio.sleep(random.uniform(0.5, 1.5))

            # 60% chance to use Enter, 40% to click
            if random.random() < 0.6:
                await self.page.press(self.locators.LOGIN_NEXT_BUTTON, "Enter")
            else:
                await self.page.click(self.locators.LOGIN_NEXT_BUTTON, force=True)

        except Exception:
            # Button might not be present, continue
            pass

        # Final wait for login completion
        await asyncio.sleep(random.uniform(2.0, 4.0))

class LoginPage(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.locators = LoginPageLocators()

    async def input_username(self, username):
        await self.page.wait_for_selector(self.locators.USERNAME_INPUT2)
        await self.page.fill(self.locators.USERNAME_INPUT2, username)

    async def input_password(self, password):
        await self.page.wait_for_selector(self.locators.PASSWORD_INPUT2)
        await self.page.fill(self.locators.PASSWORD_INPUT2, password)

    async def click_login(self):
        element = await self.page.wait_for_selector(self.locators.LOGIN_BUTTON2)
        box = await element.bounding_box()
        x = box.x
        y = box.y
        await self.page.click(self.locators.LOGIN_BUTTON2)
        await self.page.wait_for_load_state('networkidle')

    async def is_login_success(self):
        try:
            await self.page.wait_for_load_state('networkidle')
            current_url = self.page.url
            success = current_url != "https://localhost:5001/Auth/Login"
            logging.info(f"Login {'successful' if success else 'failed'}")
            return success
        except Exception as e:
            logging.error(f"Error checking login status: {str(e)}")
            return False

class GoogleSearchPage:
    def __init__(self, page):
        self.page = page

    async def perform_search(self, query):
        """Perform a search on Google"""
        try:
            print(f"Searching for: {query}")

            # Wait for and click the search box
            search_box = self.page.locator('[name="q"]')
            await search_box.wait_for(timeout=10000)

            # Clear any existing text and type new query
            await search_box.fill('')
            await asyncio.sleep(random.uniform(0.5, 1.0))
            await search_box.type(query, delay=random.uniform(50, 150))

            # Press Enter or click search button
            await search_box.press('Enter')

            # Wait for results to load
            await self.page.wait_for_load_state('networkidle', timeout=15000)

            # Verify results loaded
            results = self.page.locator('#rso')
            await results.wait_for(timeout=10000)

            print(f"✓ Successfully searched for: {query}")
            return True

        except Exception as e:
            print(f"✗ Failed to search for '{query}': {e}")
            return False

    async def get_search_suggestions(self):
        """Get search suggestions if available"""
        try:
            suggestions = self.page.locator('ul[role="listbox"] li')
            if await suggestions.count() > 0:
                suggestion_texts = []
                for i in range(min(3, await suggestions.count())):
                    text = await suggestions.nth(i).inner_text()
                    suggestion_texts.append(text)
                return suggestion_texts
            return []
        except:
            return []

    async def click_random_result(self):
        """Click on a random search result"""
        try:
            # Find search result links
            result_links = self.page.locator('#search a[href*="http"]:not([href*="google.com])')
            count = await result_links.count()

            if count > 0:
                # Click random result (but not the first one to avoid ads)
                index = random.randint(1, min(5, count - 1))
                await result_links.nth(index).click()
                await self.page.wait_for_load_state('networkidle', timeout=10000)

                # Go back to search results
                await self.page.go_back()
                await self.page.wait_for_load_state('networkidle', timeout=10000)
                print("✓ Clicked result and returned")
                return True
            return False
        except Exception as e:
            print(f"Failed to click result: {e}")
            return False

class BingPageWindow(BasePage):
    def __init__(self, page: Page):
        super().__init__(page)
        self.locators = BingLocators()

    async def get_frame_needed(self):
        try:
            for i in range(5):
                frames = self.page.frames
                print(frames)
                frames_checked = []
                for frame in frames:
                    print(frame)
                    if frame not in frames_checked:
                        try:
                            if frame.is_detached():
                                continue
                            # Use wait_for with short timeout instead of count()
                            await frame.locator(self.locators.INCOMPLETE_OFFERS).first.wait_for(timeout=1000)
                            return frame
                        except TimeoutError:
                            # Element not found in this frame, continue
                            continue
                        except Exception as frame_error:
                            print(f"Frame error: {frame_error}")
                            continue
                        finally:
                            frames_checked.append(frame.url)
            return None
        except Exception as e:
            print(e)
            return None

    async def complete_rewards_human_like(self, window):
        for i in range(3):
            print(i)

            # Add random delay between iterations
            await asyncio.sleep(random.uniform(2, 5))
            window.restore()
            await self.click_rewards_card_human_like()
            window.minimize()
            frame = await self.get_frame_needed()
            window.restore()
            await self.click_offers_human_like(frame)
            window.minimize()
            # Vary the sleep time more naturally
            sleep_time = random.uniform(-5, 5)#random.randint(70, 100) +
            await asyncio.sleep(sleep_time)

    async def click_rewards_card_human_like(self):
        await self.page.wait_for_selector(self.locators.REWARD_CARD)

        # Random delay before interaction
        await asyncio.sleep(random.uniform(0.5, 2.0))

        # Scroll element into view gradually
        await self.human_like_scroll_to_element(self.locators.REWARD_CARD)

        # Brief pause as if reading/deciding
        await asyncio.sleep(random.uniform(0.3, 1.0))

        # Hover first, then click
        await self.page.locator(self.locators.REWARD_CARD).hover()
        await asyncio.sleep(random.uniform(0.1, 0.3))
        await self.page.click(self.locators.REWARD_CARD)

    async def click_offers_human_like(self, frame_used):
        if not frame_used:
            return

        print(frame_used)
        await frame_used.wait_for_selector(self.locators.INCOMPLETE_OFFERS)

        # Add human-like delays
        await asyncio.sleep(random.uniform(1.0, 3.0))

        # Hover before clicking
        await frame_used.locator(self.locators.INCOMPLETE_OFFERS).hover()
        await asyncio.sleep(random.uniform(0.2, 0.5))
        await frame_used.click(self.locators.INCOMPLETE_OFFERS)

    async def perform_search_human_like(self, query, window):
        """Human-like search with realistic typing and interaction patterns"""

        await self.page.wait_for_selector(self.locators.SEARCH_BOX)

        # Random delay before starting (thinking time)
        await asyncio.sleep(random.uniform(0.5, 2.5))

        # Clear search box first (human-like behavior)
        window.restore()
        await self.page.click(self.locators.SEARCH_BOX, force=True)
        window.minimize()
        await asyncio.sleep(random.uniform(0.1, 0.3))

        # Select all and clear (Ctrl+A, Delete)
        await self.page.press(self.locators.SEARCH_BOX, "Control+a")
        await asyncio.sleep(random.uniform(0.05, 0.15))
        await self.page.press(self.locators.SEARCH_BOX, "Delete")

        # Brief pause before typing
        await asyncio.sleep(random.uniform(0.2, 0.8))

        # Type with human-like speed and occasional pauses
        await self.type_like_human(self.locators.SEARCH_BOX, query)

        # Random pause before submitting (reading/reviewing)
        await asyncio.sleep(random.uniform(0.5, 2.0))

        # Randomly choose between Enter and clicking search button
        if random.random() < 0.7:  # 70% chance to use Enter
            await self.page.press(self.locators.SEARCH_BOX, "Enter")
        else:
            # Click search button instead
            try:
                await self.page.click(self.locators.SEARCH_BUTTON)
            except:
                # Fallback to Enter if button not found
                await self.page.press(self.locators.SEARCH_BOX, "Enter")

        # Wait for search results with random delay
        await asyncio.sleep(random.uniform(1.5, 4.0))

    async def click_profile_icon_human_like(self, window):
        """Human-like profile icon clicking with realistic delays"""
        try:
            await asyncio.sleep(random.uniform(0.5, 1.5))

            await self.page.wait_for_selector(self.locators.PROFILE_ICON)
            await self.page.hover(self.locators.PROFILE_ICON)
            await asyncio.sleep(random.uniform(0.2, 0.6))
            window.restore()
            await self.page.click(self.locators.PROFILE_ICON, force=True)
            window.minimize()
            await asyncio.sleep(random.uniform(0.8, 2.0))

        except Exception as e:
            print(f"Error clicking profile icon: {e}")
            await self.take_screenshot()

    async def bing_log_in_human_like(self, username, password, window):
        # Wait for email input and add human delay
        await self.page.wait_for_selector(self.locators.INPUT_EMAIL)
        await asyncio.sleep(random.uniform(0.5, 1.2))

        # Click on email field (focus)
        window.restore()
        await self.page.click(self.locators.INPUT_EMAIL, force=True)
        window.minimize()
        await asyncio.sleep(random.uniform(0.2, 0.5))

        # Clear field if needed (human-like)
        await self.page.press(self.locators.INPUT_EMAIL, "Control+a")
        await asyncio.sleep(random.uniform(0.05, 0.15))

        # Type email with human-like behavior
        await self.type_like_human(self.locators.INPUT_EMAIL, username)

        # Brief pause before proceeding (reviewing what was typed)
        await asyncio.sleep(random.uniform(0.8, 2.0))

        # Randomly choose between Enter or clicking Next button (70% Enter)
        if random.random() < 0.7:
            await self.page.press(self.locators.INPUT_EMAIL, "Enter")
        else:
            await self.page.click(self.locators.LOGIN_NEXT_BUTTON, force=True)

        # Wait for password field transition
        await self.page.wait_for_selector(self.locators.INPUT_PASSWORD)
        await asyncio.sleep(random.uniform(1.0, 2.5))

        # Click on password field
        window.restore()
        await self.page.click(self.locators.INPUT_PASSWORD, force=True)
        window.minimize()
        await asyncio.sleep(random.uniform(0.2, 0.6))

        # Type password with human-like behavior
        await self.type_like_human(self.locators.INPUT_PASSWORD, password)

        # Pause before submitting (double-checking password)
        await asyncio.sleep(random.uniform(1.0, 2.8))

        # Submit password - again randomly choose method
        if random.random() < 0.7:
            await self.page.press(self.locators.INPUT_PASSWORD, "Enter")
        else:
            await self.page.click(self.locators.LOGIN_NEXT_BUTTON, force=True)

        # Wait for any additional prompts/2FA/stay signed in
        await asyncio.sleep(random.uniform(2.0, 4.0))

        # Handle the final "Stay signed in?" or similar prompt
        try:
            # Wait a bit to see if the button appears
            await self.page.wait_for_selector(self.locators.LOGIN_NEXT_BUTTON, timeout=3000)
            await asyncio.sleep(random.uniform(0.5, 1.5))

            # 60% chance to use Enter, 40% to click
            if random.random() < 0.6:
                window.restore()
                await self.page.press(self.locators.LOGIN_NEXT_BUTTON, "Enter")
                window.minimize()
            else:
                await self.page.click(self.locators.LOGIN_NEXT_BUTTON, force=True)

        except Exception:
            # Button might not be present, continue
            pass

        # Final wait for login completion
        await asyncio.sleep(random.uniform(2.0, 4.0))


    async def type_like_human(self, selector, text):
        """Type text with human-like speed and occasional mistakes"""

        # Base typing speed (characters per second)
        base_speed = random.uniform(2.5, 4.5)  # 2.5-4.5 chars/sec

        for i, char in enumerate(text):
            # Random variation in typing speed
            char_delay = (1.0 / base_speed) + random.uniform(-0.1, 0.2)
            char_delay = max(0.05, char_delay)  # Minimum delay

            # Occasionally pause longer (thinking, looking at keyboard)
            if random.random() < 0.08:  # 8% chance
                await asyncio.sleep(random.uniform(0.3, 1.2))

            # Rare typo simulation (very conservative)
            if random.random() < 0.02 and i > 0:  # 2% chance, not on first char
                # Type wrong character then backspace
                wrong_chars = 'qwertyuiopasdfghjklzxcvbnm'
                wrong_char = random.choice(wrong_chars)
                await self.page.type(selector, wrong_char, delay=char_delay * 1000)
                await asyncio.sleep(random.uniform(0.2, 0.5))  # Realize mistake
                await self.page.press(selector, "Backspace")
                await asyncio.sleep(random.uniform(0.1, 0.3))

            # Type the actual character
            await self.page.type(selector, char, delay=char_delay * 1000)

            # Occasional pause at word boundaries
            if char == ' ' and random.random() < 0.3:  # 30% chance at spaces
                await asyncio.sleep(random.uniform(0.1, 0.4))