import requests


class HHApi:
    BASE_URL = "https://api.hh.ru"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
            "Accept": "application/json",
            "Connection": "keep-alive"
        })

    def search_company(self, name):
        res = self.session.get(
            f"{self.BASE_URL}/employers",
            params={
                "text": name,
                "area": 113,  # Россия
                "per_page": 1
            }
        )

        data = res.json()
        print("DEBUG:", data)  # временно

        items = data.get("items", [])
        return items[0] if items else None

    def get_company_details(self, company_id):
        res = self.session.get(f"{self.BASE_URL}/employers/{company_id}")
        return res.json()

    def get_vacancies(self, company_id):
        res = self.session.get(
            f"{self.BASE_URL}/vacancies",
            params={"employer_id": company_id, "per_page": 20}
        )
        return res.json().get("items", [])

    def parse_vacancy(self, v):
        salary = v.get("salary") or {}
        return {
            "hh_id": v["id"],
            "name": v["name"],
            "salary_from": salary.get("from"),
            "salary_to": salary.get("to"),
            "currency": salary.get("currency"),
            "url": v["alternate_url"],
            "requirement": v.get("snippet", {}).get("requirement"),
            "responsibility": v.get("snippet", {}).get("responsibility")
        }