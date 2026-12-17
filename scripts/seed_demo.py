"""Seed an initialized local PostgreSQL database with synthetic demonstration data."""
import os
from pathlib import Path

import bcrypt
import psycopg2
from dotenv import load_dotenv


def main():
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    required = ("DATABASE_URL", "ADMIN_PASSWORD", "ANALYST_PASSWORD")
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise SystemExit("Set environment variables: " + ", ".join(missing))
    with psycopg2.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            for city in ("Gurgaon", "Hyderabad", "Kolkata", "Mumbai"):
                cur.execute("INSERT INTO cities(city_name) VALUES (%s) ON CONFLICT DO NOTHING", (city,))
                cur.execute("""
                    INSERT INTO localities(locality_name, city_id)
                    SELECT 'Demo District', city_id FROM cities WHERE city_name = %s
                    ON CONFLICT DO NOTHING
                """, (city,))
            cur.execute("""
                INSERT INTO agents(contact_name, company_name, email)
                SELECT 'Demo Agent', 'Demo Agency', 'agent@example.invalid'
                WHERE NOT EXISTS (SELECT 1 FROM agents WHERE email = 'agent@example.invalid')
            """)
            for index, city in enumerate(("Gurgaon", "Hyderabad", "Kolkata", "Mumbai"), 1):
                cur.execute("""
                    INSERT INTO listings(prop_id, property_type, transact_type, bedroom_num,
                        furnish_id, min_area_sqft, price_inr, price_sqft, prop_name,
                        register_date, city_id, locality_id, agent_id)
                    SELECT %s, 'Apartment', 1, %s, 2, %s, %s, %s, %s,
                        DATE '2024-01-01' + %s, c.city_id, l.locality_id, a.agent_id
                    FROM cities c JOIN localities l ON l.city_id = c.city_id
                    CROSS JOIN agents a
                    WHERE c.city_name = %s AND l.locality_name = 'Demo District'
                        AND a.email = 'agent@example.invalid'
                    ORDER BY a.agent_id LIMIT 1
                    ON CONFLICT (prop_id) DO NOTHING
                """, (f"DEMO-{index}", index, 800 * index, 4000000 * index,
                      5000, f"Synthetic apartment {index}", index * 30, city))
            cur.execute("""
                INSERT INTO transactions(listing_id, sale_price, transaction_date, buyer_name, notes)
                SELECT listing_id, price_inr, DATE '2024-06-01', 'Demo Buyer', 'Synthetic demo transaction'
                FROM listings l WHERE prop_id IN ('DEMO-1', 'DEMO-2')
                AND NOT EXISTS (SELECT 1 FROM transactions t WHERE t.listing_id = l.listing_id
                                AND t.notes = 'Synthetic demo transaction')
            """)
            for username, role in (("admin", "admin"), ("analyst", "analyst")):
                password = os.environ[f"{username.upper()}_PASSWORD"]
                hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
                cur.execute("""
                    INSERT INTO users(username, email, hashed_pw, role) VALUES (%s, %s, %s, %s)
                    ON CONFLICT (username) DO NOTHING
                """, (username, f"{username}@example.invalid", hashed, role))
            for view in ("mv_price_trends", "mv_locality_demand", "mv_agent_performance"):
                cur.execute(f"REFRESH MATERIALIZED VIEW {view}")
    print("Synthetic demo data ready. Existing accounts were left unchanged.")


if __name__ == "__main__":
    main()
