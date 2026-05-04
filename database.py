from models import Student, StudentCreate, StudentUpdate
from typing import Dict, List, Optional


class StudentDatabase:
    def __init__(self):
        self.students: Dict[str, Student] = {}
        self.registration_by_course: Dict[str, int] = {"GES": 0, "GEC": 0}
        self.ids_generated: Dict[str, set] = {"GES": set(), "GEC": set()}

    def create(self, student_create: StudentCreate) -> Student:
        course = student_create.course.upper()

        if course not in self.registration_by_course:
            raise ValueError(f"Curso inválido: {course}. Cursos disponíveis: GES, GEC")

        self.registration_by_course[course] += 1
        registration = self.registration_by_course[course]

        student_id = f"{course}{registration}"
        self.ids_generated[course].add(registration)

        student = Student(
            id=student_id,
            registration=registration,
            name=student_create.name,
            email=student_create.email,
            course=course,
        )

        self.students[student_id] = student
        return student

    def list(self) -> List[Student]:
        return list(self.students.values())

    def find(self, student_id: str) -> Optional[Student]:
        return self.students.get(student_id.upper())

    def update(self, student_id: str, student_update: StudentUpdate) -> Optional[Student]:
        student_id = student_id.upper()
        student = self.students.get(student_id)

        if not student:
            return None

        if student_update.name is not None:
            student.name = student_update.name
        if student_update.email is not None:
            student.email = student_update.email
        if student_update.course is not None:
            student.course = student_update.course.upper()

        return student

    def delete(self, student_id: str) -> bool:
        student_id = student_id.upper()
        if student_id in self.students:
            del self.students[student_id]
            return True
        return False

    def reset(self) -> None:
        self.students.clear()
        self.registration_by_course = {"GES": 0, "GEC": 0}
        self.ids_generated = {"GES": set(), "GEC": set()}

db = StudentDatabase()
