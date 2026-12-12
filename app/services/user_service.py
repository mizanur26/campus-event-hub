"""Module 1: User & Role Management Service."""

from __future__ import annotations

from typing import Any

from app.models import UserCreate
from app.repositories import UserRepository


class UserService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    def register_user(self, payload: UserCreate) -> dict[str, Any]:
        normalized_email = payload.email.strip().lower()
        existing = self.user_repo.get_by_email(normalized_email)
        if existing:
            raise ValueError(f"Email '{normalized_email}' is already registered.")
        return self.user_repo.create(
            name=payload.name.strip(),
            email=normalized_email,
            role=payload.role.value,
            student_id=payload.student_id.strip() if payload.student_id else None,
        )

    def get_user(self, user_id: int) -> dict[str, Any]:
        user = self.user_repo.get_by_id(user_id)
        if not user:
            raise LookupError(f"User {user_id} not found.")
        return user

    def list_users(self) -> list[dict[str, Any]]:
        return self.user_repo.list_all()
