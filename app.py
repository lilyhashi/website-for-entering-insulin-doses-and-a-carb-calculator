from flask import Flask, render_template, url_for, request, redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
db = SQLAlchemy(app)

class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.String(200), nullable=False)
    completed = db.Column(db.Integer, default=0)
    date_created = db.Column(db.String(30), default=lambda: datetime.now().strftime('%B %d, %Y – %I:%M %p'))

    def __repr__(self):
        return f'<Todo {self.id}>'



@app.route('/', methods=['POST', 'GET'])
def index():
    if request.method == 'POST':
        tasks_content = request.form['content']
        new_task = Todo(content=tasks_content)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/')
        except:
            return 'There was an issue adding your task'

    else:
        tasks = Todo.query.order_by(Todo.date_created).all()
        return render_template('index.html', tasks=tasks)
    

@app.route('/delete/<int:id>')
def delete(id):
    task_to_delete = Todo.query.get_or_404(id)

    try:
        db.session.delete(task_to_delete)
        db.session.commit()
        return redirect(url_for('entries'))
    except:
        return 'There was an issue deleting your task'

@app.route('/update/<int:id>', methods=['POST', 'GET'])
def update(id):
    tasks = Todo.query.get_or_404(id)

    if request.method == 'POST':
        tasks.content = request.form['content']

        try:
            db.session.commit()
            return redirect('/entries')
        except:
            return 'There was in issue updating your task'
    else:
        return render_template('update.html', tasks=tasks)

# Show all tasks
@app.route('/entries', methods=['POST', 'GET'])
def entries():
    if request.method == 'POST':
        tasks_content = request.form['content']
        new_task = Todo(content=tasks_content)

        try:
            db.session.add(new_task)
            db.session.commit()
            return redirect('/entries')
        except:
            return 'There was an issue adding your task'
    else:
        tasks = Todo.query.order_by(Todo.date_created).all()
        return render_template('entries.html', tasks=tasks)

@app.route('/carb_calc', methods=['GET', 'POST'])
def carb_calc():
    result = None
    if request.method == 'POST':
        try:
            carb_ratio_value = float(request.form['carb_ratio'])
            carb_ratio = 1 / carb_ratio_value
            carb_ratio_div_2 = carb_ratio_value / 2

            def round_insulin(x, base=carb_ratio_div_2):
                return base * round(x / base)

            food_carb_values = [float(x) for x in request.form.getlist('food_carbs') if x.strip() != ""]
            total_in_all_foods = sum(food_carb_values)
            rounded_total = round_insulin(total_in_all_foods)
            insulin_to_take = rounded_total * carb_ratio

            result = {
                "insulin": insulin_to_take
            }
        except Exception as e:
            result = {"error": str(e)}

    return render_template('carb_calc.html', result=result)


if __name__ == "__main__":
    app.run(debug=True)
