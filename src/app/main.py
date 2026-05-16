from fastapi import FastAPI, HTTPException, status

from app.database import db
from app.models import Student, StudentCreate, StudentUpdate

app = FastAPI()


@app.post("/api/v1/alunos/", response_model=Student, status_code=status.HTTP_201_CREATED)
def criar_aluno(student_create: StudentCreate):
    try:
        student = db.create(student_create)
        return student
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@app.get("/api/v1/alunos/", response_model=list[Student])
def list():
    return db.list()


@app.get("/api/v1/alunos/{student_id}", response_model=Student)
def find(student_id: str):
    student = db.find(student_id)

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com ID '{student_id}' não encontrado",
        )

    return student


@app.patch("/api/v1/alunos/{student_id}", response_model=Student)
def update(student_id: str, updated_student: StudentUpdate):
    try:
        student = db.update(student_id, updated_student)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com ID '{student_id}' não encontrado",
        )

    return student


@app.delete("/api/v1/alunos/{student_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(student_id: str):
    student = db.delete(student_id)

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com ID '{student_id}' não encontrado",
        )


@app.delete("/api/v1/alunos/", status_code=status.HTTP_204_NO_CONTENT)
def reset():
    db.reset()
