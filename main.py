from src.db_manager import DBManager


def load_data(db):
    try:
        print("\nПробуем загрузить данные с API...")

        from src.config import COMPANIES
        from src.hh_api import HHApi

        api = HHApi()

        for name in COMPANIES:
            print(f"\nПоиск: {name}")

            company = api.search_company(name)
            if not company:
                print("Не найдено")
                continue

            details = api.get_company_details(company["id"])

            company_id = db.insert_company(
                {
                    "hh_id": company["id"],
                    "name": details.get("name"),
                    "description": details.get("description"),
                    "url": details.get("url"),
                    "vacancies_url": details.get("vacancies_url"),
                }
            )

            vacancies = api.get_vacancies(company["id"])

            for v in vacancies:
                db.insert_vacancy(api.parse_vacancy(v), company_id)

            print(f"Загружено вакансий: {len(vacancies)}")

    except Exception as e:
        print("\nAPI недоступен, используем тестовые данные")

        from src.test_data_loader import TEST_COMPANIES, TEST_VACANCIES

        for company in TEST_COMPANIES:
            company_id = db.insert_company(company)

            if company["hh_id"] in TEST_VACANCIES:
                for vacancy in TEST_VACANCIES[company["hh_id"]]:
                    db.insert_vacancy(vacancy, company_id)

        print("Тестовые данные загружены")


def main():
    print("СТАРТ ПРОГРАММЫ")

    db = DBManager()
    db.create_tables()

    load_data(db)

    print("\nКомпании и вакансии:")
    print(db.get_companies_and_vacancies_count())

    print("\nСредняя зарплата:")
    print(db.get_avg_salary())

    db.close()


if __name__ == "__main__":
    main()
