# locators.py
class GoogleLocators:
    SEARCH_BOX = "[name='q']"
    SEARCH_BUTTON = "[name='btnK']"
    IMAGES_TAB = "a:has-text('Images')"
    FIRST_IMAGE = "div[data-ri='0'] img"
    FIRST_IMAGE_LINK = "div[data-ri='0'] a"
    NAV_ICON = "span.SJajHc.NVbCr"
    GOOGLE_ICON = "[class='lnXdpd']"
    #google trend locator
    GOOGLE_TREND_NEXT = "xpath=//*[@id='trend-table']/div[2]/div/div[2]/span[3]/button/div"

class BingLocators:
    SEARCH_BOX = "#sb_form_q"
    SEARCH_BUTTON = "[name='btnK']"
    IMAGES_TAB = "#b-scopeListItem-images"
    FIRST_IMAGE = "div[data-ri='0'] img"
    FIRST_IMAGE_LINK = "div[data-ri='0'] a"
    PROFILE_ICON = "#id_l"#usernameEntry put it here
    MAIN_SIGN_IN = ".id_text_signin"
    NEXT_IN_LOG_IN = "#idSIButton9"
    INPUT_EMAIL = "#usernameEntry"#"#i0116"
    INPUT_PASSWORD = "#passwordEntry"
    DAILY_SEARCH = ".daily_search_row span:nth-child(2)"
    '''<div class="daily_search_row"><span>DAILY SEARCH</span><span>42/90</span></div>'''
    REWARD_CARD = "[class='id_button tooltip  linkBtn']"
    INCOMPLETE_OFFERS = '.promo_cont[role="banner"][aria-label*="Offer not Completed"]'  # Most flexible
    IMG_ANIMATED = "[class='img_animated']"
    LOGIN_NEXT_BUTTON = '[data-testid="primaryButton"]'

class BingLocatorsList:
    # Each attribute is now a list of selectors to try in order
    SEARCH_BOX = ["#sb_form_q", "[name='q']"]
    SEARCH_BUTTON = ["[name='btnK']", "#search_icon"]
    IMAGES_TAB = ["#b-scopeListItem-images", "[data-title='Images']"]
    FIRST_IMAGE = ["div[data-ri='0'] img", ".mimg:first-child"]
    FIRST_IMAGE_LINK = ["div[data-ri='0'] a", ".mimg:first-child parent a"]
    PROFILE_ICON = ["#id_l", ".id_avatar"]
    MAIN_SIGN_IN = [".id_text_signin", "[title='Sign in']"]
    NEXT_IN_LOG_IN = ["#idSIButton9", "[type='submit']"]
    INPUT_EMAIL = ["#i0116", "[name='loginfmt']", "#usernameEntry","[name='loginfmt']",
                   "input[type='email']","input[id='usernameEntry']",".fui-Input__input",
                   ".r12stul0","input.fui-Input__input","//input[@id='usernameEntry']",
               "//input[@type='email']","//input[@aria-describedby='field-8__validationMessage']",
                   "input[aria-describedby='field-8__validationMessage']",".fui-Input__input.r12stul0",
                   ".fui-Input__input.r12stul0.___j4z8wj0"]
    INPUT_PASSWORD = ["#i0118", "[name='passwd']"]
    DAILY_SEARCH = [".daily_search_row span:nth-child(2)", ".rewards-counter"]


class LoginPageLocators:
    LOGIN_BUTTON2 = 'button.btn.btn-primary.px-4[type="submit"]:has-text("Login")'
    PASSWORD_INPUT2 = '#Input_Password'
    USERNAME_INPUT2 = '#Input_Username'
    USERNAME_INPUT = "[id='Username']"  # or "input#Username"
    PASSWORD_INPUT = "[id='Password']"  # or "input#Password"
    LOGIN_BUTTON = "button.account-btn"  # or "button[type='submit']"

