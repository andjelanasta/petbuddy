# =============================================================================
#  Autor: Đorđević Anastasija, 2021/0586
#  PetBuddy — Selenium WebDriver | UI testovi 5.3 (pretraga čuvara, AJAX)
# =============================================================================
"""UI testovi liste i AJAX filtriranja čuvara (SSU 5.3)."""

import unittest

from selenium.webdriver.common.by import By

from base import UITest


class CuvariUITest(UITest):
    """UI testovi pretrage čuvara sa AJAX osvežavanjem."""

    def test_lista_se_ucitava(self):
        self.otvori('/cuvari/')
        self.assertTrue(self.driver.find_element(By.ID, 'lista-cuvara').is_displayed())

    def test_ajax_filtriranje_po_gradu(self):
        """Unos grada osvežava listu bez ponovnog učitavanja strane (SSU 5.3.2)."""
        d = self.driver
        self.otvori('/cuvari/')
        polje = d.find_element(By.NAME, 'grad')
        polje.clear()
        polje.send_keys('Beograd')
        # osiguraj okidanje AJAX-a (ako JS sluša input/keyup)
        d.execute_script(
            "arguments[0].dispatchEvent(new Event('input',{bubbles:true}));"
            "arguments[0].dispatchEvent(new KeyboardEvent('keyup',{bubbles:true}));",
            polje)
        self.wait.until(
            lambda drv: 'Beograd' in drv.find_element(By.ID, 'lista-cuvara').text)
        self.assertIn('Beograd', d.find_element(By.ID, 'lista-cuvara').text)


if __name__ == '__main__':
    unittest.main()
