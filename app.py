from flask import Flask
from extensions import db, jwt

app = Flask(__name__)
from datetime import timedelta
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=1)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///task_manager.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["JWT_SECRET_KEY"] = "super-secret-key"


db.init_app(app)
jwt.init_app(app)

from routes.auth import auth_bp
app.register_blueprint(auth_bp, url_prefix="/auth")

from routes.tasks import task_bp
app.register_blueprint(task_bp)


@app.route("/")
def home():
    return {"message": "Task Manager API is running"}

if __name__ == "__main__":
    app.run(debug=True)

