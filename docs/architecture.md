# Architecture and Request Flow

This guide explains how the helpdesk system is structured and what happens during each user action.

## High-Level Architecture

```mermaid
flowchart LR
    A[User Browser] -->|HTTP GET/POST| B[Flask Routes in app.py]
    B -->|Query/Insert/Update/Delete| C[SQLAlchemy ORM]
    C -->|SQL| D[(SQLite helpdesk.db)]
    D -->|Rows| C
    C -->|Python objects| B
    B -->|render_template| E[Jinja Templates]
    E -->|HTML Response| A
```

What each part does:
- User Browser: sends requests and renders HTML pages.
- Flask Routes: receives requests, controls app behavior.
- SQLAlchemy ORM: converts Python operations into SQL.
- SQLite: stores ticket data on disk.
- Jinja Templates: build dynamic HTML views.

## Page Rendering Flow (GET /)

```mermaid
sequenceDiagram
    participant U as User
    participant F as Flask route (/)
    participant O as SQLAlchemy
    participant DB as SQLite
    participant T as Jinja template

    U->>F: GET /
    F->>O: Build query with filters
    O->>DB: SELECT tickets
    DB-->>O: Result rows
    O-->>F: Ticket objects
    F->>T: render_template(index.html, data)
    T-->>U: HTML page
```

## Ticket Creation Flow (POST /)

```mermaid
sequenceDiagram
    participant U as User
    participant F as Flask route (/)
    participant O as SQLAlchemy
    participant DB as SQLite

    U->>F: POST / (form data)
    F->>F: Validate required fields
    F->>O: Create Ticket object
    O->>DB: INSERT ticket row
    DB-->>O: Commit success
    O-->>F: Saved object
    F-->>U: Redirect to GET /
```

## Ticket Update Flow (POST /update/<id>)

```mermaid
sequenceDiagram
    participant U as User
    participant F as Flask route (/update/<id>)
    participant O as SQLAlchemy
    participant DB as SQLite

    U->>F: POST update data
    F->>O: Query ticket by id
    O->>DB: SELECT by id
    DB-->>O: Row
    O-->>F: Ticket object
    F->>F: Change object fields
    F->>DB: COMMIT transaction
    F-->>U: Redirect to GET /
```

## Data Boundaries (Beginner Explanation)

Think of this app as layers:
- Presentation layer: templates and CSS
- Application layer: Flask routes and business decisions
- Data layer: SQLAlchemy + SQLite

Why this matters:
- You can change styling without rewriting database logic.
- You can improve database design without changing every template.
- Each layer has a clear job.

## Design Notes

Current design is simple and good for learning:
- Single model (Ticket)
- Single main app file (app.py)
- Server-rendered HTML templates

As the project grows, common next evolution steps are:
1. Move routes into Flask blueprints.
2. Move models to separate module.
3. Add service functions for business rules.
4. Add tests around route behavior and model operations.
