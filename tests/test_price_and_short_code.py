import unittest

from nb_tn import NorwegianNormalizer


class PriceAndShortCodeTests(unittest.TestCase):
    def check(self, cases, **options):
        normalizer = NorwegianNormalizer(**options)
        for written, spoken in cases.items():
            with self.subTest(written=written):
                self.assertEqual(normalizer.normalize(written), spoken)

    def test_comma_dash_is_a_price_without_a_currency_marker(self):
        self.check({
            "Nå 49,-": "Nå førtini kroner",
            "Bare 1,- i dag.": "Bare en krone i dag.",
            "1 299,- totalt": "ett tusen to hundre og nittini kroner totalt",
            "kr 49,-": "førtini kroner",
        })

    def test_comma_dash_needs_the_norwegian_number_locale(self):
        report = NorwegianNormalizer(currency_locale="en-US").analyze("49,-")
        self.assertNotIn("kroner", report.text)

    def test_price_per_unit(self):
        self.check({
            "49,- pr. stk": "førtini kroner per stykk",
            "150 kr pr. mnd": "hundre og femti kroner per måned",
            "49,- per stk.": "førtini kroner per stykk.",
            "49,- pr. stk. Kjøp nå.": "førtini kroner per stykk. Kjøp nå.",
        })
        self.check({"49,- pr. mnd": "førtini kroner per månad"}, language="nn")

    def test_sms_short_code_is_read_in_pairs(self):
        self.check({
            "Svar STOPP til 2012 for å melde deg av.": "Svar STOPP til tjue tolv for å melde deg av.",
            "Send RUNG til 2007.": "Send RUNG til tjue null sju.",
            "SMS JA til 2600": "SMS JA til tjueseks hundre",
            "Send JA til 26005.": "Send JA til to seks null null fem.",
        })

    def test_counts_and_years_are_not_short_codes(self):
        normalizer = NorwegianNormalizer()
        for written in ("Send SMS til 4000 kunder.", "fra 2010 til 2012", "Vi sender SMS til 2012 kunder."):
            with self.subTest(written=written):
                self.assertIn("tusen", normalizer.normalize(written))


if __name__ == "__main__":
    unittest.main()
