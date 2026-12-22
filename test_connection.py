import unittest
import requests
import cloudscraper


headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

class TestCloudflareBypass(unittest.TestCase):

    def test_raw_connection_failure(self):
        r = requests.get("https://downloads.khinsider.com", headers=headers)
        # raw connection should not be working, we should get 403
        # this is becaue we assume we must bypass cloudflare
        self.assertNotEqual(r.status_code, 200)
        self.assertEqual(r.status_code, 403)

    def test_cloudflare_bypass(self):
        scraper = cloudscraper.create_scraper()
        request = scraper.get("https://downloads.khinsider.com")
        self.assertEqual(request.status_code, 200)

if __name__ == '__main__':
    unittest.main()