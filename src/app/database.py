import os
from typing import List, Optional

from dotenv import load_dotenv
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

from app.models import Student, StudentCreate, StudentUpdate


load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/alunos",
)

engine = create_engine(DATABASE_URL, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


class Base(DeclarativeBase):
    pass


class StudentRecord(Base):
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(primary_key=True)
    registration: Mapped[int] = mapped_column(nullable=False, index=True)
    name: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(nullable=False, unique=True)
    course: Mapped[str] = mapped_column(nullable=False, index=True)


Base.metadata.create_all(bind=engine)


class StudentDatabase:
    valid_courses = {"GES", "GEC"}

    def _session(self) -> Session:
        return SessionLocal()

    @staticmethod
    def _to_student(record: StudentRecord) -> Student:
        return Student.model_validate(record)

    def create(self, student_create: StudentCreate) -> Student:
        course = student_create.course.upper()

        if course not in self.valid_courses:
            raise ValueError(f"Curso inválido: {course}. Cursos disponíveis: GES, GEC")

        with self._session() as session:
            last_registration = session.scalar(
                select(func.max(StudentRecord.registration)).where(StudentRecord.course == course)
            )
            registration = (last_registration or 0) + 1
            student_id = f"{course}{registration}"

            record = StudentRecord(
                id=student_id,
                registration=registration,
                name=student_create.name,
                email=student_create.email,
                course=course,
            )

            session.add(record)
            session.commit()
            session.refresh(record)
            return self._to_student(record)

    def list(self) -> List[Student]:
        with self._session() as session:
            records = session.scalars(
                select(StudentRecord).order_by(StudentRecord.course, StudentRecord.registration)
            ).all()
            return [self._to_student(record) for record in records]

    def find(self, student_id: str) -> Optional[Student]:
        with self._session() as session:
            record = session.get(StudentRecord, student_id.upper())
            return self._to_student(record) if record else None

    def update(self, student_id: str, student_update: StudentUpdate) -> Optional[Student]:
        with self._session() as session:
            record = session.get(StudentRecord, student_id.upper())

            if not record:
                return None

            if student_update.name is not None:
                record.name = student_update.name
            if student_update.email is not None:
                record.email = student_update.email
            if student_update.course is not None:
                course = student_update.course.upper()
                if course not in self.valid_courses:
                    raise ValueError(f"Curso inválido: {course}. Cursos disponíveis: GES, GEC")
                record.course = course

            session.commit()
            session.refresh(record)
            return self._to_student(record)

    def delete(self, student_id: str) -> bool:
        with self._session() as session:
            record = session.get(StudentRecord, student_id.upper())

            if not record:
                return False

            session.delete(record)
            session.commit()
            return True

    def reset(self) -> None:
        with self._session() as session:
            session.query(StudentRecord).delete()
            session.commit()


db = StudentDatabase()
