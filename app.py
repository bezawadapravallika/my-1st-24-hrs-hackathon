from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import csv

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)

# -----------------------
# Database Models
# -----------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    plan_amount = db.Column(db.Integer)
    plan_duration = db.Column(db.Integer)
    start_date = db.Column(db.DateTime, default=datetime.utcnow)
    saved_amount = db.Column(db.Integer, default=0)
    completed = db.Column(db.Boolean, default=False)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    amount = db.Column(db.Integer)
    category = db.Column(db.String(50))
    date = db.Column(db.DateTime, default=datetime.utcnow)

# -----------------------
# Routes
# -----------------------
@app.route('/', methods=['GET'])
def index():
    # Serve the simple expense tracker index page
    return render_template('index.html')


@app.route('/add_expense', methods=['POST'])
def add_expense():
    data = request.get_json() or {}
    amount = data.get('amount', '')
    category = data.get('category', '')
    try:
        # normalize amount to float-like string
        amt = float(amount)
    except Exception:
        return jsonify({'status': 'error', 'message': 'Invalid amount'}), 400

    # Append to CSV
    with open('expenses.csv', 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([amt, category])

    return jsonify({'status': 'success'})


@app.route('/get_expenses', methods=['GET'])
def get_expenses():
    expenses = []
    try:
        with open('expenses.csv', 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            headers = next(reader, None)
            for row in reader:
                if not row:
                    continue
                # expect [amount, category]
                amt = row[0]
                cat = row[1] if len(row) > 1 else ''
                expenses.append({'amount': amt, 'category': cat})
    except FileNotFoundError:
        # no file yet
        pass

    return jsonify(expenses)

@app.route('/dashboard/<int:user_id>', methods=['GET', 'POST'])
def dashboard(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        amount = int(request.form['amount'])
        category = request.form['category']
        expense = Expense(user_id=user.id, amount=amount, category=category)
        db.session.add(expense)
        db.session.commit()
    expenses = Expense.query.filter_by(user_id=user.id).all()
    total_expense = sum([e.amount for e in expenses])
    return render_template('dashboard.html', user=user, expenses=expenses, total_expense=total_expense)

# -----------------------
# Auto-create database & run app
# -----------------------
if __name__ == '__main__':
    # Ensure the database is created within the application context
    with app.app_context():
        db.create_all()
    app.run(debug=True)