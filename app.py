from flask import Flask
from repositories.database import init
from controllers.auth import bp

app = Flask(__name__)
init()
app.register_blueprint(bp)

@app.route('/')
def home():
    return '<h1>EduSpace</h1><h2>Система онлайн-освіти</h2><p>Платформа для навчання студентів.</p><a href="/register">Реєстрація</a>'

if __name__ == '__main__':
    app.run()
