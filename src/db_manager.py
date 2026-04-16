import psycopg2

from src.config import DB_CONFIG


class DBManager:

    def __init__(self):
        self.create_database()
        self.conn = psycopg2.connect(**DB_CONFIG)
        self.cur = self.conn.cursor()

    def create_database(self):
        conn = psycopg2.connect(
            host=DB_CONFIG["host"],
            port=DB_CONFIG["port"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"],
            database="postgres",
        )
        conn.autocommit = True
        cur = conn.cursor()

        cur.execute(
            f"SELECT 1 FROM pg_database WHERE datname = '{DB_CONFIG['database']}'"
        )
        if not cur.fetchone():
            cur.execute(f"CREATE DATABASE {DB_CONFIG['database']}")

        cur.close()
        conn.close()

    def create_tables(self):
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS companies (
                company_id SERIAL PRIMARY KEY,
                hh_id INTEGER UNIQUE,
                name TEXT,
                description TEXT,
                url TEXT,
                vacancies_url TEXT
            )
        """)

        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS vacancies (
                vacancy_id SERIAL PRIMARY KEY,
                hh_id INTEGER UNIQUE,
                name TEXT,
                salary_from INTEGER,
                salary_to INTEGER,
                currency TEXT,
                url TEXT,
                requirement TEXT,
                responsibility TEXT,
                company_id INTEGER REFERENCES companies(company_id)
            )
        """)

        self.conn.commit()

    def insert_company(self, data):
        self.cur.execute(
            """
            INSERT INTO companies (hh_id, name, description, url, vacancies_url)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (hh_id) DO UPDATE SET name = EXCLUDED.name
            RETURNING company_id
        """,
            (
                data["hh_id"],
                data["name"],
                data["description"],
                data["url"],
                data["vacancies_url"],
            ),
        )

        self.conn.commit()
        return self.cur.fetchone()[0]

    def insert_vacancy(self, data, company_id):
        self.cur.execute(
            """
            INSERT INTO vacancies (hh_id, name, salary_from, salary_to, currency, url,
                                   requirement, responsibility, company_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (hh_id) DO NOTHING
        """,
            (
                data["hh_id"],
                data["name"],
                data["salary_from"],
                data["salary_to"],
                data["currency"],
                data["url"],
                data["requirement"],
                data["responsibility"],
                company_id,
            ),
        )

        self.conn.commit()

    def get_companies_and_vacancies_count(self):
        self.cur.execute("""
            SELECT c.name, COUNT(v.vacancy_id)
            FROM companies c
            LEFT JOIN vacancies v ON c.company_id = v.company_id
            GROUP BY c.name
        """)
        return self.cur.fetchall()

    def get_all_vacancies(self):
        self.cur.execute("""
            SELECT c.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN companies c ON v.company_id = c.company_id
        """)
        return self.cur.fetchall()

    def get_avg_salary(self):
        self.cur.execute("""
            SELECT AVG(
                COALESCE((salary_from + salary_to)/2, salary_from, salary_to)
            )
            FROM vacancies
        """)
        result = self.cur.fetchone()[0]
        return result or 0

    def get_vacancies_with_higher_salary(self):
        avg = self.get_avg_salary()

        self.cur.execute(
            """
            SELECT c.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN companies c ON v.company_id = c.company_id
            WHERE COALESCE((salary_from + salary_to)/2, salary_from, salary_to) > %s
        """,
            (avg,),
        )
        return self.cur.fetchall()

    def get_vacancies_with_keyword(self, keyword):
        self.cur.execute(
            """
            SELECT c.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN companies c ON v.company_id = c.company_id
            WHERE v.name ILIKE %s
        """,
            (f"%{keyword}%",),
        )
        return self.cur.fetchall()

    def close(self):
        self.cur.close()
        self.conn.close()
