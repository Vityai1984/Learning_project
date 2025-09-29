# db_connector.py
from typing import List, Dict, Any, Tuple, Optional
import traceback

try:
    import mysql.connector
except Exception:
    mysql = None  # type: ignore

DB_CONFIG = {
    "host": "127.0.0.1",
    "user": "root",
    "password": "password",
    "database": "sakila",
    "port": 3306,
}

#DB_CONFIG = {
#    "host": "ich-db.edu.itcareerhub.de",
#    "user": "ich1",
#    "password": "password",
#    "database": "sakila",
#    "port": 3306,
#}


class DBConnector:
    """Connector for Sakila MySQL or mock data if cannot connect."""

    def __init__(self, config: Optional[dict] = None, use_mock_if_fail: bool = True):
        self.config = config or DB_CONFIG
        self.conn = None
        self.mock = False
        self._mock_films = []
        self._setup_mock()
        if mysql is None:
            print("mysql connector library not available -> using mock data.")
            self.mock = True
            return
        try:
            self.conn = mysql.connector.connect(**self.config)
        except Exception as exc:
            print("Could not connect to MySQL. Using mock data.")
            self.mock = True if use_mock_if_fail else False

    def _setup_mock(self):
        self._mock_films = [
            {'film_id': 1, 'title': 'The Matrix', 'description': 'A hacker discovers reality.', 'release_year': 1999, 'categories': ['Science Fiction', 'Action']},
            {'film_id': 2, 'title': 'Inception', 'description': 'Dream heist thriller.', 'release_year': 2010, 'categories': ['Science Fiction', 'Thriller']},
            {'film_id': 3, 'title': 'The Godfather', 'description': 'Mafia family saga.', 'release_year': 1972, 'categories': ['Crime', 'Drama']},
            {'film_id': 4, 'title': 'Interstellar', 'description': 'Space exploration.', 'release_year': 2014, 'categories': ['Science Fiction', 'Drama']},
            {'film_id': 5, 'title': 'Amelie', 'description': 'Parisian story.', 'release_year': 2001, 'categories': ['Romance', 'Comedy']},
        ]

    def close(self):
        if self.conn:
            self.conn.close()

    def get_genres(self) -> List[str]:
        if self.mock:
            genres = set(g for f in self._mock_films for g in f.get('categories', []))
            return sorted(genres)
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("SELECT name FROM category ORDER BY name")
            rows = cursor.fetchall()
            cursor.close()
            return [r['name'] for r in rows]
        except Exception:
            return []

    def get_year_range(self) -> Tuple[Optional[int], Optional[int]]:
        if self.mock:
            years = [f['release_year'] for f in self._mock_films if f.get('release_year')]
            if not years:
                return (None, None)
            return (min(years), max(years))
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("SELECT MIN(release_year) AS min_y, MAX(release_year) AS max_y FROM film")
            row = cursor.fetchone()
            cursor.close()
            return (row.get('min_y'), row.get('max_y'))
        except Exception:
            return (None, None)

    def get_all_years(self) -> List[int]:
        if self.mock:
            years = sorted({f['release_year'] for f in self._mock_films if f.get('release_year')})
            return years
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("SELECT DISTINCT release_year FROM film ORDER BY release_year")
            rows = cursor.fetchall()
            cursor.close()
            years = [r['release_year'] for r in rows if r.get('release_year') is not None]
            return years
        except Exception:
            return []

    def search_by_keyword(self, keyword: str, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        if self.mock:
            kw = keyword.lower()
            filtered = [f for f in self._mock_films if kw in (f.get('title','')+ ' ' + f.get('description','')).lower()]
            return filtered[offset: offset + limit]
        try:
            cursor = self.conn.cursor(dictionary=True)
            sql = "SELECT film_id, title, description, release_year FROM film WHERE title LIKE %s OR description LIKE %s ORDER BY title LIMIT %s OFFSET %s"
            like = f"%{keyword}%"
            cursor.execute(sql, (like, like, limit, offset))
            rows = cursor.fetchall()
            cursor.close()
            return rows
        except Exception:
            return []

    def search_by_genre(self, genre: str, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        if self.mock:
            res = []
            for f in self._mock_films:
                for g in f.get('categories', []):
                    if genre.lower() in g.lower():
                        res.append(f)
                        break
            return res[offset: offset + limit]
        try:
            cursor = self.conn.cursor(dictionary=True)
            sql = ("SELECT DISTINCT f.film_id, f.title, f.description, f.release_year FROM film f "
                   "JOIN film_category fc ON f.film_id = fc.film_id "
                   "JOIN category c ON fc.category_id = c.category_id "
                   "WHERE c.name LIKE %s ORDER BY f.title LIMIT %s OFFSET %s")
            cursor.execute(sql, (f"%{genre}%", limit, offset))
            rows = cursor.fetchall()
            cursor.close()
            return rows
        except Exception:
            return []

    def search_by_year_range(self, year_from: int, year_to: int, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        if self.mock:
            res = [f for f in self._mock_films if f.get('release_year') is not None and year_from <= f['release_year'] <= year_to]
            return res[offset: offset + limit]
        try:
            cursor = self.conn.cursor(dictionary=True)
            sql = "SELECT film_id, title, description, release_year FROM film WHERE release_year BETWEEN %s AND %s ORDER BY title LIMIT %s OFFSET %s"
            cursor.execute(sql, (year_from, year_to, limit, offset))
            rows = cursor.fetchall()
            cursor.close()
            return rows
        except Exception:
            return []

    # === NEW count methods ===
    def count_by_keyword(self, keyword: str) -> int:
        if self.mock:
            kw = keyword.lower()
            return sum(1 for f in self._mock_films if kw in (f.get('title','')+ ' ' + f.get('description','')).lower())
        try:
            cursor = self.conn.cursor()
            sql = "SELECT COUNT(*) FROM film WHERE title LIKE %s OR description LIKE %s"
            like = f"%{keyword}%"
            cursor.execute(sql, (like, like))
            (cnt,) = cursor.fetchone()
            cursor.close()
            return cnt or 0
        except Exception:
            return 0

    def count_by_genre(self, genre: str) -> int:
        if self.mock:
            return sum(1 for f in self._mock_films for g in f.get('categories', []) if genre.lower() in g.lower())
        try:
            cursor = self.conn.cursor()
            sql = ("SELECT COUNT(DISTINCT f.film_id) FROM film f "
                   "JOIN film_category fc ON f.film_id = fc.film_id "
                   "JOIN category c ON fc.category_id = c.category_id "
                   "WHERE c.name LIKE %s")
            cursor.execute(sql, (f"%{genre}%",))
            (cnt,) = cursor.fetchone()
            cursor.close()
            return cnt or 0
        except Exception:
            return 0

    def count_by_year_range(self, year_from: int, year_to: int) -> int:
        if self.mock:
            return sum(1 for f in self._mock_films if f.get('release_year') is not None and year_from <= f['release_year'] <= year_to)
        try:
            cursor = self.conn.cursor()
            sql = "SELECT COUNT(*) FROM film WHERE release_year BETWEEN %s AND %s"
            cursor.execute(sql, (year_from, year_to))
            (cnt,) = cursor.fetchone()
            cursor.close()
            return cnt or 0
        except Exception:
            return 0
