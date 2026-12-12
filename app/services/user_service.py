"""Module 1: User & Role Management Service."""

from __future__ import annotations

from typing import Any

from app.models import UserCreate
from app.repositories import UserRepository


class UserService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    def register_user(self, payload: UserCreate) -> dict[str, Any]:
        existing = self.user_repo.get_by_email(payload.email)
        if existing:
            raise ValueError(f"Email '{payload.email}' is already registered.")
        return self.user_repo.create(
            name=payload.name,
            email=payload.email,
            role=payload.role.value,
            student_id=payload.student_id,
        )

    def get_user(self, user_id: int) -> dict[str, Any]:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise LookupError(f"User {user_id} not found.")
        return user

    def list_users(self) -> list[dict[str, Any]]:
        return self.user_repo.list_all()
