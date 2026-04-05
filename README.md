# Django Performance Demo

A minimal Django project that demonstrates common ORM performance issues and their fixes. Built as a companion to the [Backend Performance Optimization](https://ankitjang.one/blog/how-to-optimise-performance) blog post.

## What It Demonstrates

- **N+1 Query Problem** — A deliberately unoptimised view that fires 100+ queries for 50 orders
- **select_related + prefetch_related** — The same view optimised to 3 queries
- **Database Indexing** — Before/after `EXPLAIN ANALYZE` showing Seq Scan → Index Scan
- **Django Debug Toolbar** — SQL panel showing duplicate queries, Profiling panel showing call trees
- **cProfile + snakeviz** — Python-level profiling with flame graph visualisation

## Quick Start

```bash
git clone https://github.com/your-username/django-perf-demo.git
cd django-perf-demo
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt

# Migrate and seed data
uv run python manage.py migrate
uv run python manage.py seed_perf_data

# Run the server (use --nothreading for the Profiling panel)
uv run python manage.py runserver --nothreading
```

## Demo Views

| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | Redirects to slow view |
| `http://localhost:8000/demo/orders/slow/` | N+1 queries (100+ queries) |
| `http://localhost:8000/demo/orders/fast/` | Optimised (3 queries) |
| `http://localhost:8000/admin/` | Django admin (create superuser to access) |

## Profiling Tools

### 1. Django Debug Toolbar

Enabled by default. Open any page and you'll see the toolbar on the right side.

**SQL Panel** — Shows total query count, each individual query with execution time, duplicate query detection, and `EXPLAIN` output. The slow view will show 100+ queries with "Duplicated" badges.

**Profiling Panel** — Click the checkbox in the toolbar to enable. Shows a collapsible call tree with cumulative time, own time, and call count. The slow view's call tree will show the N+1 pattern as hundreds of repeated database calls.

> Run with `--nothreading` for the Profiling panel to work on Python 3.12+.

### 2. cProfile + snakeviz

Profile the slow view from the command line:

```bash
uv run python perf_demo/profile_view.py
```

This generates `perf_demo/output.prof`. Visualise it in the browser:

```bash
uv pip install snakeviz
snakeviz perf_demo/output.prof
```

The flame graph shows where time is spent. Look for wide blocks — those are your bottlenecks.

### 3. EXPLAIN ANALYZE (PostgreSQL)

The `explain_demo.sql` file demonstrates index impact. Run it against a PostgreSQL database:

```bash
psql -h localhost -U dev -d your_database -f perf_demo/explain_demo.sql
```

This shows:
1. **Before index** — `Seq Scan` (full table scan)
2. **After index** — `Index Scan` (uses composite index)

### 4. explain_demo Management Command

For a quick terminal demo without PostgreSQL:

```bash
uv run python manage.py explain_demo
```

Shows `EXPLAIN QUERY PLAN` output before and after adding an index on SQLite.

## Project Structure

```
django-perf-demo/
├── manage.py
├── perf_demo_project/
│   ├── settings.py          # Debug toolbar + profiling enabled
│   ├── urls.py
│   └── wsgi.py
├── perf_demo/
│   ├── models.py            # Customer, Product, Order, OrderItem
│   ├── views.py             # slow vs fast views
│   ├── urls.py
│   ├── admin.py
│   ├── profile_view.py      # cProfile script
│   ├── explain_demo.sql     # PostgreSQL EXPLAIN ANALYZE demo
│   └── management/commands/
│       ├── seed_perf_data.py  # Seed 200 orders
│       └── explain_demo.py    # SQLite EXPLAIN demo
├── templates/perf_demo/
│   └── order_list.html
└── requirements.txt
```

## Tech Stack

- Django 4.2+
- django-debug-toolbar (SQL + Profiling panels)
- SQLite (default, no setup required)
- cProfile + snakeviz (optional, for flame graph profiling)
