import sqlite3
import pandas as pd

from seed_db import DB_PATH

def get_connection():
    return sqlite3.connect(DB_PATH)

def _apply_filters(base_query: str, filters: dict = None, group_by: str = None,
                   order_by: str = None, limit: int = None):
    """
    Appends WHERE clauses dynamically from a filters dict.
    Supported keys: year, department, status, gender
    """
    conditions = []
    params = []

    if filters:
        if filters.get("year") and filters["year"] != "All":
            conditions.append("dd.year = ?")
            params.append(int(filters["year"]))

        if filters.get("department") and filters["department"] != "All":
            conditions.append("dept.department_name = ?")
            params.append(filters["department"])

        if filters.get("status") and filters["status"] != "All":
            conditions.append("fv.status = ?")
            params.append(filters["status"])

        if filters.get("gender") and filters["gender"] != "All":
            conditions.append("dp.gender = ?")
            params.append(filters["gender"])


    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)
    if group_by:
        base_query += f" GROUP BY {group_by}"
    if order_by:
        base_query += f" ORDER BY {order_by}"
    if limit:
        base_query += f" LIMIT {limit}"
    return base_query, params

def get_distinct_years() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT year FROM dim_dates ORDER BY year").fetchall()
    conn.close()
    return ["All"] + [str(r[0]) for r in rows]

def get_distinct_departments() -> list:
    conn = get_connection()
    rows = conn.execute("SELECT DISTINCT department_name FROM dim_departments ORDER BY department_name").fetchall()
    conn.close()
    return ["All"] + [r[0] for r in rows]


def get_total_visits(filters: dict = None) -> int:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT COUNT(*) FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters)
    results = conn.execute(query, params).fetchone()[0]
    conn.close()
    return results

def get_total_revenue(filters: dict = None) -> float:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT COALESCE(SUM(fv.bill_amount), 0) FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters)
    results = conn.execute(query, params).fetchone()[0]
    conn.close()
    return round(results, 2)

def get_avg_wait_time(filters: dict = None) -> float:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT COALESCE(AVG(fv.wait_time_mins), 0) FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters)
    results = conn.execute(query, params).fetchone()[0]
    conn.close()
    return round(results, 1)

def get_avg_stay_days(filters: dict = None) -> float:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT COALESCE(AVG(fv.stay_days), 0) FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters)
    results = conn.execute(query, params).fetchone()[0]
    conn.close()
    return round(results, 1)
# CHART DATA QUERIES

def get_visits_by_department(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT dept.department_name, COUNT(*) AS visits
        FROM fact_visits fv
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="dept.department_name", order_by="visits DESC")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_revenue_by_department(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT dept.department_name, ROUND(SUM(fv.bill_amount), 2) AS revenue
        FROM fact_visits fv
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="dept.department_name", order_by="revenue DESC")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_monthly_visits_trend(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT dd.year, dd.month, dd.month_name,
               COUNT(*) AS visits,
               ROUND(AVG(fv.wait_time_mins), 1) AS avg_wait
        FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="dd.year, dd.month", order_by="dd.year,dd.month")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    if not df.empty:
        df["period"] = df["month_name"] + "-" + df["year"].astype(str)
    return df
def get_status_distribution(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT fv.status, COUNT(*) AS count
        FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="fv.status", order_by="count DESC")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_age_group_distribution(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT
            CASE
                WHEN dp.age < 18 THEN '0-17 (Child)'
                WHEN dp.age < 35 THEN '18-34 (Young Adult)'
                WHEN dp.age < 55 THEN '35-54 (Adult)'
                WHEN dp.age < 70 THEN '55-69 (Senior)'
                ELSE '70+ (Elderly)'
            END AS age_group,
            COUNT(*) AS visits
        FROM fact_visits fv
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        """, filters, group_by="age_group", order_by="visits DESC")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_gender_split(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT dp.gender, COUNT(*) AS visits
        FROM fact_visits fv
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        """, filters, group_by="dp.gender")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_wait_time_heatmap(filters: dict = None) -> pd.DataFrame:
    """Returns avg wait time by department and weekday."""
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT dept.department_name,
               dd.weekday_name,
               ROUND(AVG(fv.wait_time_mins), 1) AS avg_wait
        FROM fact_visits fv
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="dept.department_name, dd.weekday_name")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_top_doctors_by_visit(filters: dict = None, limit: int = 10) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT doc.doctor_name, dept.department_name,
               COUNT(*) AS visits,
               ROUND(AVG(fv.bill_amount), 2) AS avg_bill
        FROM fact_visits fv
        JOIN dim_doctors doc ON fv.doctor_id = doc.doctor_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="doc.doctor_name", order_by="visits DESC", limit=limit)
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_top_diagnoses(filters: dict = None, limit: int = 10) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT fv.diagnosis, COUNT(*) AS count,
               ROUND(AVG(fv.bill_amount), 2) AS avg_bill
        FROM fact_visits fv
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        """, filters, group_by="fv.diagnosis", order_by="count DESC", limit=limit)
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_city_visits(filters: dict = None) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
        SELECT dp.city, COUNT(*) AS visits,
               ROUND(SUM(fv.bill_amount), 2) AS revenue
        FROM fact_visits fv
        JOIN dim_patients dp ON fv.patient_id = dp.patient_id
        JOIN dim_dates dd ON fv.date_id = dd.date_id
        JOIN dim_departments dept ON fv.department_id = dept.department_id
        """, filters, group_by="dp.city", order_by="visits DESC")
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

def get_raw_visits_table(filters: dict = None, limit: int = 200) -> pd.DataFrame:
    conn = get_connection()
    query, params = _apply_filters("""
         SELECT
             fv.visit_id,
             dp.full_name AS patient,
             dp.age,
             dp.gender,
             doc.doctor_name AS doctor,
             dept.department_name AS department,
             dd.full_date AS visits_date,
             fv.diagnosis,
             fv.status,
             fv.wait_time_mins AS wait_mins,
             fv.stay_days,
             fv.bill_amount
         FROM fact_visits fv
         JOIN dim_patients dp ON fv.patient_id = dp.patient_id
         JOIN dim_doctors doc ON fv.doctor_id = doc.doctor_id
         JOIN dim_departments dept ON fv.department_id = dept.department_id
         JOIN dim_dates dd ON fv.date_id = dd.date_id
         """, filters, order_by="dd.full_date DESC", limit=limit)
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df