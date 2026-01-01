from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..models import Task
from ..dependencies import get_current_user, get_db

router = APIRouter(prefix="/api/v1/tasks", tags=["Tasks"])

@router.post("/")
def create_task(task: dict, db: Session = Depends(get_db),
                user = Depends(get_current_user)):
    new_task = Task(
        title=task["title"],
        description=task["description"],
        owner_id=user.id
    )
    db.add(new_task)
    db.commit()
    return {"message": "Task created"}

@router.get("/")
def get_tasks(db: Session = Depends(get_db),
              user = Depends(get_current_user)):
    return db.query(Task).filter(Task.owner_id == user.id).all()

@router.delete("/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db),
                user = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(404, "Task not found")

    if task.owner_id != user.id and user.role != "admin":
        raise HTTPException(403, "Not allowed")

    db.delete(task)
    db.commit()
    return {"message": "Task deleted"}
