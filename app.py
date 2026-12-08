import os
from flask import Flask
from repositories.database import init
from controllers import catalog,auth,learning,management,api

def create_app():
    app=Flask(__name__)
    app.secret_key=os.environ.get('SECRET_KEY','local-demo-change-me')
    for module in (catalog,auth,learning,management,api):
        app.register_blueprint(module.bp)
    init()
    from repositories.database import DB
    print("EduSpace: 2 questions / 2 paragraphs update | DB:", DB, flush=True)
    return app

app=create_app()
if __name__=='__main__':
    app.run(host='127.0.0.1',port=5000,debug=False)
