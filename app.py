from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "recipe_manager_secret_key"

DATABASE = "recipes.db"

CATEGORIES = [
    {"name": "Breakfast", "url": "breakfast"},
    {"name": "Lunch", "url": "lunch"},
    {"name": "Dinner", "url": "dinner"},
    {"name": "Snacks", "url": "snacks"}
]

CATEGORY_MAP = {
    "breakfast": "Breakfast",
    "lunch": "Lunch",
    "dinner": "Dinner",
    "snacks": "Snacks"
}


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    # create table once when app starts
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            ingredients TEXT NOT NULL,
            instructions TEXT NOT NULL,
            cooking_time INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def get_cooking_time_from_form():
    # form has hours + minutes, but DB stores minutes
    hours = int(request.form.get("hours", 0))
    minutes = int(request.form.get("minutes", 0))
    return hours * 60 + minutes


@app.route("/")
def index():
    search = request.args.get("search", "")

    conn = get_db_connection()

    if search:
        recipes = conn.execute("""
            SELECT * FROM recipes
            WHERE title LIKE ? OR category LIKE ? OR ingredients LIKE ?
        """, (f"%{search}%", f"%{search}%", f"%{search}%")).fetchall()
    else:
        recipes = conn.execute("SELECT * FROM recipes").fetchall()

    conn.close()
    return render_template("index.html", recipes=recipes, search=search)


@app.route("/categories")
def categories():
    return render_template("categories.html", categories=CATEGORIES)


@app.route("/category/<category_url>")
def category_recipes(category_url):
    category_name = CATEGORY_MAP.get(category_url)

    conn = get_db_connection()
    recipes = conn.execute("""
        SELECT * FROM recipes
        WHERE LOWER(TRIM(category)) = LOWER(TRIM(?))
    """, (category_name,)).fetchall()
    conn.close()

    return render_template(
        "category_recipes.html",
        recipes=recipes,
        category_name=category_name
    )


@app.route("/shopping-list")
def shopping_list():
    conn = get_db_connection()
    recipes = conn.execute("SELECT title, ingredients FROM recipes").fetchall()
    conn.close()

    return render_template("shopping_list.html", recipes=recipes)


@app.route("/settings")
def settings():
    return render_template("settings.html")


@app.route("/add", methods=["GET", "POST"])
def add_recipe():
    if request.method == "POST":
        title = request.form["title"]
        category = request.form["category"]
        ingredients = request.form["ingredients"]
        instructions = request.form["instructions"]
        cooking_time = get_cooking_time_from_form()

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO recipes (title, category, ingredients, instructions, cooking_time)
            VALUES (?, ?, ?, ?, ?)
        """, (title, category, ingredients, instructions, cooking_time))
        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    return render_template("add.html")


@app.route("/details/<int:id>")
def details(id):
    conn = get_db_connection()
    recipe = conn.execute("SELECT * FROM recipes WHERE id = ?", (id,)).fetchone()
    conn.close()

    return render_template("details.html", recipe=recipe)


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_recipe(id):
    conn = get_db_connection()
    recipe = conn.execute("SELECT * FROM recipes WHERE id = ?", (id,)).fetchone()

    if request.method == "POST":
        title = request.form["title"]
        category = request.form["category"]
        ingredients = request.form["ingredients"]
        instructions = request.form["instructions"]
        cooking_time = get_cooking_time_from_form()

        conn.execute("""
            UPDATE recipes
            SET title = ?, category = ?, ingredients = ?, instructions = ?, cooking_time = ?
            WHERE id = ?
        """, (title, category, ingredients, instructions, cooking_time, id))

        conn.commit()
        conn.close()

        return redirect(url_for("index"))

    conn.close()
    return render_template("edit.html", recipe=recipe)


@app.route("/delete/<int:id>")
def delete_recipe(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM recipes WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/clear", methods=["POST"])
def clear_data():
    # used in settings to wipe all recipes
    conn = get_db_connection()
    conn.execute("DELETE FROM recipes")
    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/change-theme", methods=["POST"])
def change_theme():
    session["theme"] = request.form["theme"]
    return redirect(url_for("settings"))


if __name__ == "__main__":
    create_table()
    app.run(host="0.0.0.0", port=5000)