# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Đorđević Anastasija, 2021/0586| Selenium WebDriver — zajednička osnova
#  Preduslov: aplikacija pokrenuta (python manage.py runserver) i baza
#  popunjena (python manage.py napuni_bazu).
#  Okruženje: PETBUDDY_URL (podr. localhost:8000), HEADLESS=0 da vidiš prozor.
# =============================================================================
"""Osnovna klasa za Selenium WebDriver UI testove sistema PetBuddy."""
import os
import unittest

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

BASE_URL = os.environ.get('PETBUDDY_URL', 'http://localhost:8000')


class UITest(unittest.TestCase):
    """Zajednička osnova: pokreće Chrome i nudi pomoćne metode."""

    @classmethod
    def setUpClass(cls):
        opts = Options()
        if os.environ.get('HEADLESS', '1') == '1':
            opts.add_argument('--headless=new')
        opts.add_argument('--window-size=1400,1000')
        opts.add_argument('--no-sandbox')
        opts.add_argument('--disable-dev-shm-usage')
        cls.driver = webdriver.Chrome(options=opts)
        cls.driver.implicitly_wait(5)
        cls.wait = WebDriverWait(cls.driver, 15)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()

    def otvori(self, putanja):
        """Otvara stranicu na datoj putanji (npr. '/cuvari/')."""
        self.driver.get(BASE_URL + putanja)

    def klik(self, element):
        """Skroluje do elementa i klikće ga preko JS-a.

        Zaobilazi problem kada fiksni footer/navigacija prekriva dugme
        (ElementClickInterceptedException).
        """
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});", element)
        self.driver.execute_script("arguments[0].click();", element)

    def klik_submit(self):
        """Klikće dugme za slanje forme (button[type=submit])."""
        self.klik(self.driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]'))

    def prijava(self, username, password='lozinka123'):
        """Prijavljuje korisnika kroz formu za prijavu."""
        d = self.driver
        d.get(BASE_URL + '/prijava/')
        d.find_element(By.NAME, 'username').send_keys(username)
        d.find_element(By.NAME, 'password').send_keys(password)
        self.klik_submit()
        self.wait.until(lambda drv: '/prijava/' not in drv.current_url
                        or 'alert' in drv.page_source.lower())

    def na_stranici_za_prijavu(self):
        """True ako je trenutni URL neka stranica za prijavu.

        Tolerantno na to da li je podešen LOGIN_URL='prijava' (/prijava/) ili
        se koristi Django podrazumevana (/accounts/login/).
        """
        url = self.driver.current_url
        return '/prijava/' in url or '/accounts/login/' in url
