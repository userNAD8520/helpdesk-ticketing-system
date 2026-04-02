from flask import Flask, render_template, redirect, request, url_for
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
Scss(app)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///helpdesk.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Ticket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requester_name = db.Column(db.String(100), nullable=False)
    requester_email = db.Column(db.String(120), nullable=False)
    department = db.Column(db.String(50), nullable=False, default="General")
    priority = db.Column(db.String(20), nullable=False, default="Medium")
    status = db.Column(db.String(20), nullable=False, default="Open")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self) -> str:
        return f"Ticket {self.id} - {self.title}"


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        title = request.form["title"].strip()
        description = request.form["description"].strip()
        requester_name = request.form["requester_name"].strip()
        requester_email = request.form["requester_email"].strip()
        department = request.form["department"].strip()
        priority = request.form["priority"].strip()

        if not title or not description or not requester_name or not requester_email:
            return "ERROR: Please fill in all required fields."

        new_ticket = Ticket(
            title=title,
            description=description,
            requester_name=requester_name,
            requester_email=requester_email,
            department=department,
            priority=priority,
            status="Open"
        )

        try:
            db.session.add(new_ticket)
            db.session.commit()
            return redirect(url_for("index"))
        except Exception as e:
            return f"ERROR: {e}"

    search = request.args.get("search", "").strip()
    status_filter = request.args.get("status", "").strip()
    priority_filter = request.args.get("priority", "").strip()

    query = Ticket.query

    if search:
        query = query.filter(
            db.or_(
                Ticket.title.ilike(f"%{search}%"),
                Ticket.description.ilike(f"%{search}%"),
                Ticket.requester_name.ilike(f"%{search}%"),
                Ticket.requester_email.ilike(f"%{search}%"),
                Ticket.department.ilike(f"%{search}%")
            )
        )

    if status_filter:
        query = query.filter(Ticket.status == status_filter)

    if priority_filter:
        query = query.filter(Ticket.priority == priority_filter)

    tickets = query.order_by(Ticket.created_at.desc()).all()

    open_count = Ticket.query.filter_by(status="Open").count()
    in_progress_count = Ticket.query.filter_by(status="In Progress").count()
    closed_count = Ticket.query.filter_by(status="Closed").count()
    total_count = Ticket.query.count()

    return render_template(
        "index.html",
        tickets=tickets,
        search=search,
        status_filter=status_filter,
        priority_filter=priority_filter,
        open_count=open_count,
        in_progress_count=in_progress_count,
        closed_count=closed_count,
        total_count=total_count
    )


@app.route("/update/<int:id>", methods=["GET", "POST"])
def update(id: int):
    ticket = Ticket.query.get_or_404(id)

    if request.method == "POST":
        ticket.title = request.form["title"].strip()
        ticket.description = request.form["description"].strip()
        ticket.requester_name = request.form["requester_name"].strip()
        ticket.requester_email = request.form["requester_email"].strip()
        ticket.department = request.form["department"].strip()
        ticket.priority = request.form["priority"].strip()
        ticket.status = request.form["status"].strip()

        try:
            db.session.commit()
            return redirect(url_for("index"))
        except Exception as e:
            return f"ERROR: {e}"

    return render_template("edit.html", ticket=ticket)


@app.route("/delete/<int:id>")
def delete(id: int):
    ticket_to_delete = Ticket.query.get_or_404(id)

    try:
        db.session.delete(ticket_to_delete)
        db.session.commit()
        return redirect(url_for("index"))
    except Exception as e:
        return f"ERROR: {e}"


@app.route("/close/<int:id>")
def close_ticket(id: int):
    ticket = Ticket.query.get_or_404(id)

    try:
        ticket.status = "Closed"
        db.session.commit()
        return redirect(url_for("index"))
    except Exception as e:
        return f"ERROR: {e}"


@app.route("/reopen/<int:id>")
def reopen_ticket(id: int):
    ticket = Ticket.query.get_or_404(id)

    try:
        ticket.status = "Open"
        db.session.commit()
        return redirect(url_for("index"))
    except Exception as e:
        return f"ERROR: {e}"


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)