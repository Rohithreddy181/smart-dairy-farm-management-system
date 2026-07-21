from flask import Flask, render_template, request, redirect,url_for
import sqlite3

app = Flask(__name__)

# Create database and table
import sqlite3

conn = sqlite3.connect('database.db')
c = conn.cursor()

# animals table
c.execute('''
CREATE TABLE IF NOT EXISTS animals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    breed TEXT, 
    age INTEGER
)
''')

# milk table
c.execute('''
CREATE TABLE IF NOT EXISTS milk (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id INTEGER,
    milk_quantity REAL,
    date TEXT
)
''')

# health table
c.execute('''
CREATE TABLE IF NOT EXISTS health (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id INTEGER,
    temperature REAL,
    weight REAL,
    status TEXT,
    date TEXT
)
''')

conn.commit()
conn.close()


@app.route('/')
def index():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Total animals
    c.execute("SELECT COUNT(*) FROM animals")
    total_animals = c.fetchone()[0]

    # Total milk records
    c.execute("SELECT COUNT(*) FROM milk")
    total_milk = c.fetchone()[0]

    # Healthy cattle count
    c.execute("SELECT COUNT(*) FROM health WHERE status='Healthy'")
    healthy_count = c.fetchone()[0]

    conn.close()

    return render_template(
        'index.html',
        total_animals=total_animals,
        total_milk=total_milk,
        healthy_count=healthy_count
    )

@app.route('/add_animal', methods=['GET', 'POST'])
def add_animal():
    if request.method == 'POST':
        name=request.form['name']
        breed = request.form['breed']
        age = request.form['age']
        

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO animals (name, breed, age) VALUES (?, ?, ?)", 
               (name, breed, age))
        conn.commit()
        conn.close()

        return redirect(url_for('view_animals'))

    return render_template("add_animal.html")
@app.route('/animals')
def view_animals():
    search = request.args.get('search', '')

    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    if search:
        c.execute("""
            SELECT * FROM animals
            WHERE name LIKE ? OR breed LIKE ?
        """, ('%' + search + '%', '%' + search + '%'))

    else:
        c.execute("SELECT * FROM animals")

    animals = c.fetchall()

    conn.close()

    return render_template('animals.html', animals=animals)
@app.route('/delete/<int:id>')
def delete_animal(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM animals WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/animals')
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_animal(id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        breed = request.form['breed']
        age = request.form['age']

        c.execute("UPDATE animals SET name=?, breed=?, age=? WHERE id=?",
                  (name, breed, age, id))
        conn.commit()
        conn.close()

        return redirect(url_for('view_animals'))

    c.execute("SELECT * FROM animals WHERE id=?", (id,))
    animal = c.fetchone()
    conn.close()

    return render_template("edit_animal.html", animal=animal)
@app.route('/add_milk/<int:animal_id>', methods=['GET', 'POST'])
def add_milk(animal_id):
    if request.method == 'POST':
        milk = request.form['milk']
        date = request.form['date']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO milk (animal_id, milk_quantity, date) VALUES (?, ?, ?)",
                  (animal_id, milk, date))
        conn.commit()
        conn.close()

        return redirect(url_for('view_animals'))

    return render_template('add_milk.html', animal_id=animal_id)
@app.route('/milk/<int:animal_id>')
def view_milk(animal_id):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT milk_quantity, date FROM milk WHERE animal_id=?", (animal_id,))
    records = c.fetchall()

    conn.close()

    return render_template('view_milk.html', records=records)
@app.route('/all_milk')
def all_milk():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT animals.name, milk.milk_quantity, milk.date
        FROM milk
        JOIN animals
        ON milk.animal_id = animals.id
    """)

    data = c.fetchall()

    conn.close()

    return render_template('all_milk.html', data=data)
@app.route('/all_health')
def all_health():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT animals.name,
               health.temperature,
               health.weight,
               health.status,
               health.date
        FROM health
        JOIN animals
        ON health.animal_id = animals.id
    """)

    data = c.fetchall()

    conn.close()

    return render_template('all_health.html', data=data)
@app.route('/healthy_animals')
def healthy_animals():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT animals.name,
               health.temperature,
               health.weight,
               health.date
        FROM health
        JOIN animals
        ON health.animal_id = animals.id
        WHERE health.status='Healthy'
    """)

    data = c.fetchall()

    conn.close()

    return render_template('healthy_animals.html', data=data)
@app.route('/unhealthy_animals')
def unhealthy_animals():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT animals.name,
               health.temperature,
               health.weight,
               health.date
        FROM health
        JOIN animals
        ON health.animal_id = animals.id
        WHERE health.status='Sick'
    """)

    data = c.fetchall()

    conn.close()

    return render_template('unhealthy_animals.html', data=data)
@app.route('/add_health/<int:animal_id>', methods=['GET', 'POST'])
def add_health(animal_id):
    if request.method == 'POST':
        temp = request.form['temperature']
        weight = request.form['weight']
        status = request.form['status']
        date = request.form['date']

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute("INSERT INTO health (animal_id, temperature, weight, status, date) VALUES (?, ?, ?, ?, ?)",
                  (animal_id, temp, weight, status, date))

        conn.commit()
        conn.close()

        return redirect(url_for('view_animals'))

    return render_template('add_health.html', animal_id=animal_id)

if __name__ == '__main__':
    app.run(debug=True, port=8000)