from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///192_feedback.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ------------------- Models -------------------


class Staff(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)  # new separate username
    name = db.Column(db.String(150))
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(50))


class Feedback(db.Model):
    __tablename__ = "Feedback"  # match the exact SQLite table name
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    email = db.Column(db.String(150))
    catagory = db.Column(db.String(100))  # match your existing DB column
    message = db.Column(db.Text, nullable=False)
    anonymous = db.Column(db.String(10))  # optional, keep column if present
    date_submitted = db.Column(db.String(50))  # store as TEXT to match existing DB
    status = db.Column(db.String(50))

# ------------------- Routes -------------------


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    data = request.get_json()
    name = data.get('name') or "Anonymous"
    email = data.get('email')
    category = data.get('category')
    message = data.get('message')
    anonymous_flag = "Yes" if name == "Anonymous" else "No"
    date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status_val = "Open"

    if not message:
        return jsonify({"error": "Message cannot be empty"}), 400

    feedback = Feedback(
        name=name,
        email=email,
        catagory=category,  # matches your DB
        message=message,
        anonymous=anonymous_flag,
        date_submitted=date_now,
        status=status_val
    )
    db.session.add(feedback)
    db.session.commit()
    return jsonify({"success": True})


@app.route('/staff_login', methods=['POST'])
def staff_login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    staff = Staff.query.filter_by(username=username).first()
    if staff and staff.password == password:
        session['staff_id'] = staff.id
        session['role'] = staff.role
        return jsonify({"success": True, "role": staff.role})
    return jsonify({"error": "Invalid login"}), 401


@app.route('/get_feedback')
def get_feedback():
    if 'staff_id' not in session:
        return jsonify({"error": "Unauthorized"}), 403
    feedback_list = Feedback.query.order_by(Feedback.date_submitted.desc()).all()
    data = []
    for f in feedback_list:
        data.append({
            "name": f.name or "Anonymous",
            "email": f.email,
            "category": f.catagory,  # matches your DB
            "message": f.message,
            "status": f.status,
            "anonymous": f.anonymous,
            "date": f.date_submitted
        })
    return jsonify(data)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# ------------------- Run -------------------


if __name__ == "__main__":
    with app.app_context():
        db.create_all()  # This will create Feedback and Staff tables if they do not exist
        print("Database tables created (Feedback and Staff).")
    app.run(debug=True)