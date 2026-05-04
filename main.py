from fastapi import FastAPI, HTTPException, status
from models import Student, StudentCreate, StudentUpdate
from database import db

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


@app.get("/api/v1/alunos/{aluno_id}", response_model=Student)
def find(aluno_id: str):
    student = db.find(aluno_id)

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com ID '{aluno_id}' não encontrado",
        )
    
    return student


@app.patch("/api/v1/alunos/{aluno_id}", response_model=Student)
def update(aluno_id: str, aluno_update: StudentUpdate):
    student = db.update(aluno_id, aluno_update)

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com ID '{aluno_id}' não encontrado",
        )
    
    return student


@app.delete("/api/v1/alunos/{aluno_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete(aluno_id: str):
    student = db.delete(aluno_id)

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Aluno com ID '{aluno_id}' não encontrado",
        )


@app.delete("/api/v1/alunos/", status_code=status.HTTP_204_NO_CONTENT)
def reset():
    db.reset()