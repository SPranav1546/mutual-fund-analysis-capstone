
import sqlite3
import re
from pathlib import Path

# ============================================================
# BLUESTOCK MUTUAL FUND ANALYTICS
# DAY 2 - SQL QUERY EXECUTION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "bluestock_mf.db"
SQL_PATH = BASE_DIR / "sql" / "queries.sql"


# ============================================================
# REMOVE SQL COMMENTS
# ============================================================

def remove_sql_comments(sql):

    # Remove multiline comments
    sql = re.sub(
        r"/\*.*?\*/",
        "",
        sql,
        flags=re.DOTALL
    )

    # Remove single-line comments
    sql = re.sub(
        r"--.*?$",
        "",
        sql,
        flags=re.MULTILINE
    )

    return sql


# ============================================================
# EXECUTE QUERIES
# ============================================================

def execute_queries():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    if not SQL_PATH.exists():
        raise FileNotFoundError(
            f"SQL file not found: {SQL_PATH}"
        )

    connection = sqlite3.connect(DB_PATH)

    try:

        connection.execute("PRAGMA foreign_keys = ON")

        sql_content = SQL_PATH.read_text(
            encoding="utf-8"
        )

        sql_content = remove_sql_comments(sql_content)

        queries = [
            query.strip()
            for query in sql_content.split(";")
            if query.strip()
        ]

        print("=" * 70)
        print("BLUESTOCK MUTUAL FUND ANALYTICS")
        print("DAY 2 - ANALYTICAL SQL QUERY EXECUTION")
        print("=" * 70)

        print(f"\nTotal SQL queries detected: {len(queries)}")

        for number, query in enumerate(queries, start=1):

            print(f"\nQUERY {number}")
            print("-" * 70)

            cursor = connection.execute(query)

            # Check whether the statement returns columns
            if cursor.description is None:

                print("Statement executed successfully.")
                continue

            columns = [
                description[0]
                for description in cursor.description
            ]

            rows = cursor.fetchall()

            print(" | ".join(columns))
            print("-" * 70)

            for row in rows[:15]:

                print(
                    " | ".join(
                        str(value) if value is not None
                        else "NULL"
                        for value in row
                    )
                )

            print(
                f"\nTotal records returned: {len(rows)}"
            )

        print("\n" + "=" * 70)
        print("ALL SQL QUERIES EXECUTED SUCCESSFULLY")
        print("=" * 70)

        print("Total queries executed:", len(queries))

    finally:

        connection.close()


# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":

    execute_queries()
