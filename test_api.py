from fastapi.testclient import TestClient
from main import app
from database import db
import pytest

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown():
    db.reset()
    yield
    db.reset()

class TestStudents:
    def test_create_student_ges(self):
        response = client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "joao@example.com", "course": "GES"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "João Silva"
        assert data["email"] == "joao@example.com"
        assert data["course"] == "GES"
        assert data["id"] == "GES1"
        assert data["registration"] == 1

    def test_create_student_gec(self):
        response = client.post(
            "/api/v1/alunos/",
            json={"name": "Maria Santos", "email": "maria@example.com", "course": "GEC"},
        )
        assert response.status_code == 201
        data = response.json()
        assert data["id"] == "GEC1"
        assert data["registration"] == 1

    def test_create_three_students_per_course(self):
        students_ges = []
        for i in range(1, 4):
            response = client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno GES {i}",
                    "email": f"aluno_ges{i}@example.com",
                    "course": "GES",
                },
            )
            assert response.status_code == 201
            data = response.json()
            assert data["id"] == f"GES{i}"
            students_ges.append(data)

        students_gec = []
        for i in range(1, 4):
            response = client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno GEC {i}",
                    "email": f"aluno_gec{i}@example.com",
                    "course": "GEC",
                },
            )
            assert response.status_code == 201
            data = response.json()
            assert data["id"] == f"GEC{i}"
            students_gec.append(data)

        assert len(students_ges) == 3
        assert len(students_gec) == 3

    def test_list_students(self):
        for i in range(1, 3):
            client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno {i}",
                    "email": f"aluno{i}@example.com",
                    "course": "GES",
                },
            )

        response = client.get("/api/v1/alunos/")
        assert response.status_code == 200

        students = response.json()
        assert len(students) == 2

    def test_list_students_empty(self):
        response = client.get("/api/v1/alunos/")
        assert response.status_code == 200
        assert response.json() == []

    def test_search_student_by_id(self):
        response = client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "joao@example.com", "course": "GES"},
        )
        assert response.status_code == 201

        response = client.get("/api/v1/alunos/GES1")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == "GES1"
        assert data["name"] == "João Silva"

    def test_search_student_not_found(self):
        response = client.get("/api/v1/alunos/GES999")
        assert response.status_code == 404
        assert "não encontrado" in response.json()["detail"]

    def test_update_student(self):
        client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "joao@example.com", "course": "GES"},
        )

        response = client.patch(
            "/api/v1/alunos/GES1",
            json={"name": "João Santos", "email": "joao.santos@example.com"},
        )
        assert response.status_code == 200

        data = response.json()
        assert data["name"] == "João Santos"
        assert data["email"] == "joao.santos@example.com"
        assert data["id"] == "GES1"

    def test_update_student_partial(self):
        client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "joao@example.com", "course": "GES"},
        )

        response = client.patch("/api/v1/alunos/GES1", json={"name": "João Novo"})
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "João Novo"
        assert data["email"] == "joao@example.com"

    def test_update_student_not_found(self):
        response = client.patch(
            "/api/v1/alunos/GES999", json={"name": "Aluno Novo"}
        )
        assert response.status_code == 404

    def test_delete_student(self):
        client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "joao@example.com", "course": "GES"},
        )

        response = client.delete("/api/v1/alunos/GES1")
        assert response.status_code == 204

        response = client.get("/api/v1/alunos/GES1")
        assert response.status_code == 404

    def test_delete_student_not_found(self):
        response = client.delete("/api/v1/alunos/GES999")
        assert response.status_code == 404

    def test_id_not_reused(self):
        for i in range(1, 4):
            client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno GES {i}",
                    "email": f"aluno_ges{i}@example.com",
                    "course": "GES",
                },
            )

        response = client.delete("/api/v1/alunos/GES1")
        assert response.status_code == 204

        response = client.post(
            "/api/v1/alunos/",
            json={
                "name": "Aluno GES Novo",
                "email": "aluno_ges_novo@example.com",
                "course": "GES",
            },
        )
        assert response.status_code == 201
        assert response.json()["id"] == "GES4"

    def test_reset_students(self):
        for i in range(1, 4):
            client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno {i}",
                    "email": f"aluno{i}@example.com",
                    "course": "GES",
                },
            )

        response = client.delete("/api/v1/alunos/")
        assert response.status_code == 204

        response = client.get("/api/v1/alunos/")
        assert response.status_code == 200
        assert response.json() == []

    def test_reset_students_and_recycle_ids(self):
        client.post(
            "/api/v1/alunos/",
            json={"name": "Aluno GES 1", "email": "aluno1@example.com", "course": "GES"},
        )

        client.delete("/api/v1/alunos/")

        response = client.post(
            "/api/v1/alunos/",
            json={"name": "Novo Aluno", "email": "novo@example.com", "course": "GES"},
        )
        assert response.status_code == 201
        assert response.json()["id"] == "GES1"

    def test_invalid_email(self):
        response = client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "email_invalido", "course": "GES"},
        )
        assert response.status_code == 422

    def test_invalid_course(self):
        response = client.post(
            "/api/v1/alunos/",
            json={
                "name": "João Silva",
                "email": "joao@example.com",
                "course": "CURSO_INVALIDO",
            },
        )
        assert response.status_code == 400

    def test_case_insensitive_id(self):
        response = client.post(
            "/api/v1/alunos/",
            json={"name": "João Silva", "email": "joao@example.com", "course": "GES"},
        )
        assert response.status_code == 201

        response = client.get("/api/v1/alunos/ges1")
        assert response.status_code == 200
        assert response.json()["id"] == "GES1"

    def test_complete_flow(self):
        for i in range(1, 4):
            response = client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno GES {i}",
                    "email": f"aluno_ges{i}@example.com",
                    "course": "GES",
                },
            )
            assert response.status_code == 201

        for i in range(1, 4):
            response = client.post(
                "/api/v1/alunos/",
                json={
                    "name": f"Aluno GEC {i}",
                    "email": f"aluno_gec{i}@example.com",
                    "course": "GEC",
                },
            )
            assert response.status_code == 201

        response = client.get("/api/v1/alunos/")
        assert response.status_code == 200
        assert len(response.json()) == 6

        response = client.get("/api/v1/alunos/GES2")
        assert response.status_code == 200
        assert response.json()["id"] == "GES2"

        response = client.patch(
            "/api/v1/alunos/GES2", json={"name": "Aluno GES Dois Atualizado"}
        )
        assert response.status_code == 200
        assert response.json()["name"] == "Aluno GES Dois Atualizado"

        response = client.delete("/api/v1/alunos/GEC1")
        assert response.status_code == 204

        response = client.get("/api/v1/alunos/GEC1")
        assert response.status_code == 404

        response = client.get("/api/v1/alunos/")
        assert response.status_code == 200
        assert len(response.json()) == 5
