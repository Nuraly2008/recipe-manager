Project Title: Recipe Manager

Description:
Recipe Manager is a web application developed using Python Flask.
The purpose of this project is to help users manage cooking recipes.

The application allows users to:
- Add new recipes
- View all recipes
- Edit recipes
- Delete recipes
- Search recipes
- View recipes by category
- See ingredients in the shopping list
- Change application theme

Technologies Used:
- Python 3
- Flask
- HTML
- CSS
- SQLite

Database:
The application uses SQLite database (recipes.db).
All recipes are stored in a table with the following fields:
id, title, category, ingredients, instructions, cooking_time.

Features:
- CRUD operations (Create, Read, Update, Delete)
- Categories (Breakfast, Lunch, Dinner, Snacks)
- Search functionality
- Shopping list (ingredients from recipes)
- Settings page (theme and data management)

How to Run:
1. Install Flask:
   pip install flask

2. Run the application:
   python app.py

3. Open in browser:
   http://127.0.0.1:5000