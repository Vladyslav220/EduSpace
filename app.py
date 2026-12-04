from flask import Flask
from repositories.database import init

app = Flask(__name__)
init()

@app.route("/")
def home():
    return "<h1>EduSpace</h1><h2>Система онлайн-освіти</h2><p>Платформа для навчання студентів.</p>"

if __name__ == "__main__":
    app.run()
