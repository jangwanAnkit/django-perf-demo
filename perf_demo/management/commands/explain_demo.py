"""
Management command to demonstrate EXPLAIN QUERY PLAN before/after indexing.

Run:
    python manage.py explain_demo
"""

from django.core.management.base import BaseCommand
from django.db import connection


SQL = """
SELECT o.id, o.status, c.name
FROM perf_demo_order o
JOIN perf_demo_customer c ON o.customer_id = c.id
WHERE o.created_at > '2026-01-01'
  AND o.status IN ('pending', 'processing')
ORDER BY o.created_at DESC
LIMIT 50
"""

INDEX_SQL = """
CREATE INDEX IF NOT EXISTS idx_perf_demo_order_status_created
    ON perf_demo_order (status, created_at DESC)
"""

DROP_INDEX_SQL = "DROP INDEX IF EXISTS idx_perf_demo_order_status_created"


class Command(BaseCommand):
    help = "Demonstrate EXPLAIN QUERY PLAN before and after adding an index."

    def handle(self, *args, **options):
        with connection.cursor() as cursor:
            # Before index
            self.stdout.write(self.style.SUCCESS("\n=== BEFORE INDEX ===\n"))
            cursor.execute(f"EXPLAIN QUERY PLAN {SQL}")
            rows = cursor.fetchall()
            for row in rows:
                self.stdout.write(f"  {row[-1]}")

            # Add index
            self.stdout.write(self.style.SUCCESS("\n=== ADDING INDEX ===\n"))
            cursor.execute(INDEX_SQL)
            self.stdout.write("  Index created.\n")

            # After index
            self.stdout.write(self.style.SUCCESS("\n=== AFTER INDEX ===\n"))
            cursor.execute(f"EXPLAIN QUERY PLAN {SQL}")
            rows = cursor.fetchall()
            for row in rows:
                self.stdout.write(f"  {row[-1]}")

            # Cleanup
            cursor.execute(DROP_INDEX_SQL)
            self.stdout.write(self.style.SUCCESS("\n=== INDEX DROPPED ===\n"))
