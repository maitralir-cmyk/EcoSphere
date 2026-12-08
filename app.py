from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3, os
from datetime import datetime
from functools import wraps

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "ecosphere.db")
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
      password TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'member',
      points INTEGER NOT NULL DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS reports(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL, category TEXT NOT NULL,
      quantity REAL NOT NULL, unit TEXT NOT NULL,
      location TEXT NOT NULL, notes TEXT,
      status TEXT NOT NULL DEFAULT 'Submitted',
      created_at TEXT NOT NULL,
      FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS pickups(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      report_id INTEGER NOT NULL, requested_date TEXT NOT NULL,
      status TEXT NOT NULL DEFAULT 'Scheduled',
      FOREIGN KEY(report_id) REFERENCES reports(id)
    );
    CREATE TABLE IF NOT EXISTS listings(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL, title TEXT NOT NULL,
      category TEXT NOT NULL, description TEXT NOT NULL,
      location TEXT NOT NULL, kind TEXT NOT NULL DEFAULT 'Exchange',
      status TEXT NOT NULL DEFAULT 'Available',
      created_at TEXT NOT NULL,
      FOREIGN KEY(user_id) REFERENCES users(id)
    );
    CREATE TABLE IF NOT EXISTS activity(
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL, message TEXT NOT NULL,
      points INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL,
      FOREIGN KEY(user_id) REFERENCES users(id)
    );
    """)
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.executemany(
          "INSERT INTO users(name,email,password,role,points) VALUES(?,?,?,?,?)",
          [
            ("Aarav Sharma","aarav@demo.com","demo123","member",120),
            ("Maitrali Randhir","maitrali@demo.com","demo123","member",185),
            ("EcoSphere Admin","admin@ecosphere.com","admin123","admin",0)
          ])
        conn.commit()
    if conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0] == 0:
        users = {r["email"]:r["id"] for r in conn.execute("SELECT id,email FROM users")}
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.executemany("""INSERT INTO listings
          (user_id,title,category,description,location,kind,status,created_at)
          VALUES(?,?,?,?,?,?,?,?)""", [
          (users["aarav@demo.com"],"Engineering Mathematics Book","Books","Second-hand book in good condition.","Library block","Exchange","Available",now),
          (users["maitrali@demo.com"],"Reusable steel bottle","Daily essentials","Clean bottle, barely used.","Hostel reception","Exchange","Available",now),
          (users["aarav@demo.com"],"Extra packed meal","Food rescue","Two sealed vegetarian meal boxes. Collect soon.","Main canteen","Food","Available",now)
        ])
        conn.commit()
    conn.close()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def current_user():
    if "user_id" not in session: return None
    conn = db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    conn.close()
    return user

@app.context_processor
def inject_user():
    return {"current_user": current_user()}

@app.route("/")
def home():
    if "user_id" not in session: return redirect(url_for("login"))
    return redirect(url_for("dashboard"))

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email","").strip().lower()
        password = request.form.get("password","")
        conn = db()
        user = conn.execute("SELECT * FROM users WHERE email=? AND password=?", (email,password)).fetchone()
        conn.close()
        if user:
            session["user_id"] = user["id"]
            flash("Welcome back, " + user["name"].split()[0] + "!", "success")
            return redirect(url_for("dashboard"))
        flash("Email or password is incorrect.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    conn = db()
    user_id = session["user_id"]
    user = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    reports = conn.execute("""SELECT r.*, u.name FROM reports r JOIN users u ON r.user_id=u.id
                              ORDER BY r.id DESC LIMIT 5""").fetchall()
    listings = conn.execute("""SELECT l.*,u.name FROM listings l JOIN users u ON l.user_id=u.id
                               WHERE l.status='Available' ORDER BY l.id DESC LIMIT 6""").fetchall()
    activity = conn.execute("""SELECT * FROM activity WHERE user_id=? ORDER BY id DESC LIMIT 5""",(user_id,)).fetchall()
    stats = {
      "reports": conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0],
      "recycled": conn.execute("SELECT COALESCE(SUM(quantity),0) FROM reports WHERE category!='Food'").fetchone()[0],
      "exchanges": conn.execute("SELECT COUNT(*) FROM listings WHERE status='Claimed'").fetchone()[0],
      "food": conn.execute("SELECT COUNT(*) FROM listings WHERE kind='Food' AND status='Available'").fetchone()[0]
    }
    conn.close()
    return render_template("dashboard.html", user=user, reports=reports, listings=listings, activity=activity, stats=stats)

@app.route("/report", methods=["GET","POST"])
@login_required
def report():
    if request.method == "POST":
        category = request.form.get("category","").strip()
        location = request.form.get("location","").strip()
        notes = request.form.get("notes","").strip()
        try: quantity = float(request.form.get("quantity","0"))
        except ValueError: quantity = 0
        unit = request.form.get("unit","kg")
        if not category or not location or quantity <= 0:
            flash("Please enter a category, location and quantity greater than zero.", "error")
        else:
            conn = db()
            cur = conn.execute("""INSERT INTO reports(user_id,category,quantity,unit,location,notes,created_at)
              VALUES(?,?,?,?,?,?,?)""",(session["user_id"],category,quantity,unit,location,notes,datetime.now().strftime("%Y-%m-%d %H:%M")))
            report_id = cur.lastrowid
            conn.execute("INSERT INTO activity(user_id,message,points,created_at) VALUES(?,?,?,?)",
                         (session["user_id"],f"Submitted a {category.lower()} resource report",10,datetime.now().strftime("%Y-%m-%d %H:%M")))
            conn.execute("UPDATE users SET points=points+10 WHERE id=?",(session["user_id"],))
            conn.commit(); conn.close()
            flash(f"Report #{report_id} submitted. You earned 10 Green Points!", "success")
            return redirect(url_for("dashboard"))
    return render_template("report.html")

@app.route("/pickup", methods=["GET","POST"])
@login_required
def pickup():
    conn = db()
    if request.method == "POST":
        try: report_id = int(request.form.get("report_id","0"))
        except ValueError: report_id = 0
        date = request.form.get("requested_date","")
        report_row = conn.execute("SELECT * FROM reports WHERE id=? AND user_id=?", (report_id,session["user_id"])).fetchone()
        if not report_row or not date:
            flash("Choose one of your reports and a pickup date.", "error")
        else:
            conn.execute("INSERT INTO pickups(report_id,requested_date) VALUES(?,?)",(report_id,date))
            conn.execute("UPDATE reports SET status='Pickup scheduled' WHERE id=?",(report_id,))
            conn.commit()
            flash("Pickup request scheduled successfully.", "success")
            conn.close()
            return redirect(url_for("dashboard"))
    reports = conn.execute("SELECT * FROM reports WHERE user_id=? ORDER BY id DESC",(session["user_id"],)).fetchall()
    conn.close()
    return render_template("pickup.html", reports=reports)

@app.route("/exchange")
@login_required
def exchange():
    conn=db()
    listings=conn.execute("""SELECT l.*,u.name FROM listings l JOIN users u ON l.user_id=u.id
                             ORDER BY CASE l.status WHEN 'Available' THEN 0 ELSE 1 END,l.id DESC""").fetchall()
    conn.close()
    return render_template("exchange.html", listings=listings)

@app.route("/list", methods=["POST"])
@login_required
def create_listing():
    title=request.form.get("title","").strip()
    category=request.form.get("category","").strip()
    description=request.form.get("description","").strip()
    location=request.form.get("location","").strip()
    kind=request.form.get("kind","Exchange")
    if not all([title,category,description,location]):
        flash("Please complete all listing fields.", "error")
    else:
        conn=db()
        conn.execute("""INSERT INTO listings(user_id,title,category,description,location,kind,created_at)
          VALUES(?,?,?,?,?,?,?)""",(session["user_id"],title,category,description,location,kind,datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit(); conn.close()
        flash("Your listing is now visible to the community.", "success")
    return redirect(url_for("exchange"))

@app.route("/claim/<int:listing_id>", methods=["POST"])
@login_required
def claim(listing_id):
    conn=db()
    item=conn.execute("SELECT * FROM listings WHERE id=? AND status='Available'",(listing_id,)).fetchone()
    if not item:
        flash("This listing is no longer available.", "error")
    elif item["user_id"] == session["user_id"]:
        flash("You cannot claim your own listing.", "error")
    else:
        conn.execute("UPDATE listings SET status='Claimed' WHERE id=?",(listing_id,))
        conn.execute("UPDATE users SET points=points+15 WHERE id=?",(item["user_id"],))
        conn.execute("INSERT INTO activity(user_id,message,points,created_at) VALUES(?,?,?,?)",
                     (item["user_id"],f"{item['title']} was claimed by a community member",15,datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.execute("UPDATE users SET points=points+5 WHERE id=?",(session["user_id"],))
        conn.execute("INSERT INTO activity(user_id,message,points,created_at) VALUES(?,?,?,?)",
                     (session["user_id"],f"Claimed {item['title']}",5,datetime.now().strftime("%Y-%m-%d %H:%M")))
        flash("Listing claimed! Coordinate the handover at the listed location.", "success")
    conn.commit(); conn.close()
    return redirect(url_for("exchange"))

@app.route("/leaderboard")
@login_required
def leaderboard():
    conn=db()
    users=conn.execute("SELECT name,points FROM users WHERE role='member' ORDER BY points DESC").fetchall()
    conn.close()
    return render_template("leaderboard.html", users=users)

@app.route("/admin")
@login_required
def admin():
    user=current_user()
    if user["role"] != "admin":
        flash("Admin access only.", "error")
        return redirect(url_for("dashboard"))
    conn=db()
    reports=conn.execute("""SELECT r.*,u.name FROM reports r JOIN users u ON r.user_id=u.id ORDER BY r.id DESC""").fetchall()
    pickups=conn.execute("""SELECT p.*,r.category,r.location,u.name FROM pickups p JOIN reports r ON p.report_id=r.id
                            JOIN users u ON r.user_id=u.id ORDER BY p.id DESC""").fetchall()
    stats={
      "members":conn.execute("SELECT COUNT(*) FROM users WHERE role='member'").fetchone()[0],
      "reports":conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0],
      "available":conn.execute("SELECT COUNT(*) FROM listings WHERE status='Available'").fetchone()[0],
      "points":conn.execute("SELECT COALESCE(SUM(points),0) FROM users").fetchone()[0]
    }
    conn.close()
    return render_template("admin.html", reports=reports, pickups=pickups, stats=stats)

@app.route("/admin/report/<int:report_id>/<status>", methods=["POST"])
@login_required
def update_report(report_id,status):
    if current_user()["role"] != "admin": return redirect(url_for("dashboard"))
    allowed={"Collected","Rejected"}
    if status in allowed:
        conn=db(); conn.execute("UPDATE reports SET status=? WHERE id=?",(status,report_id)); conn.commit(); conn.close()
        flash(f"Report marked {status.lower()}.","success")
    return redirect(url_for("admin"))

@app.route("/api/stats")
@login_required
def api_stats():
    conn=db()
    result={
      "total_reports":conn.execute("SELECT COUNT(*) FROM reports").fetchone()[0],
      "available_listings":conn.execute("SELECT COUNT(*) FROM listings WHERE status='Available'").fetchone()[0],
      "food_rescue_posts":conn.execute("SELECT COUNT(*) FROM listings WHERE kind='Food'").fetchone()[0],
      "community_points":conn.execute("SELECT COALESCE(SUM(points),0) FROM users").fetchone()[0]
    }
    conn.close()
    return jsonify(result)

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
