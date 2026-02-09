from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from extensions import db
from models import Task

task_bp = Blueprint("tasks", __name__)

# CREATE TASK
@task_bp.route("/tasks", methods=["POST"])
@jwt_required()
def create_task():
    data = request.json
    user_id = int(get_jwt_identity())

    task = Task(
        title=data["title"],
        description=data.get("description"),
        user_id=user_id
    )

    db.session.add(task)
    db.session.commit()

    return {"message": "Task created successfully"}, 201


# GET TASKS (PAGINATION + FILTERS + RBAC)
@task_bp.route("/tasks", methods=["GET"])
@jwt_required()
def get_tasks():
    user_id = int(get_jwt_identity())
    claims = get_jwt()

    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 5))
    status = request.args.get("status")
    priority = request.args.get("priority")

    query = Task.query

    if claims["role"] != "admin":
        query = query.filter_by(user_id=user_id)

    if status:
        query = query.filter_by(status=status)

    if priority:
        query = query.filter_by(priority=priority)

    tasks = query.paginate(page=page, per_page=limit, error_out=False).items

    return [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "priority": task.priority
        }
        for task in tasks
    ]


# UPDATE TASK (ADMIN OVERRIDE)
@task_bp.route("/tasks/<int:id>", methods=["PUT"])
@jwt_required()
def update_task(id):
    user_id = int(get_jwt_identity())
    claims = get_jwt()

    if claims["role"] == "admin":
        task = Task.query.get(id)
    else:
        task = Task.query.filter_by(id=id, user_id=user_id).first()

    if not task:
        return {"message": "Task not found"}, 404

    data = request.json
    task.title = data.get("title", task.title)
    task.status = data.get("status", task.status)

    db.session.commit()
    return {"message": "Task updated"}


# DELETE TASK (ADMIN OVERRIDE)
@task_bp.route("/tasks/<int:id>", methods=["DELETE"])
@jwt_required()
def delete_task(id):
    user_id = int(get_jwt_identity())
    claims = get_jwt()

    if claims["role"] == "admin":
        task = Task.query.get(id)
    else:
        task = Task.query.filter_by(id=id, user_id=user_id).first()

    if not task:
        return {"message": "Task not found"}, 404

    db.session.delete(task)
    db.session.commit()
    return {"message": "Task deleted"}
