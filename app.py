from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "<h1>EduSpace</h1><h2>Система онлайн-освіти</h2><p>Платформа для навчання студентів.</p>"

if __name__ == "__main__":
    app.run()
