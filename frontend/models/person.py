"""Shared person contract for school people."""
from abc import ABC, abstractmethod


class Person(ABC):
    """Base type that validates shared person data and defines polymorphic identity."""

    def __init__(self, full_name: str, email: str = ""):
        self.full_name = full_name
        self.email = email

    @property
    def full_name(self) -> str:
        return self._full_name

    @full_name.setter
    def full_name(self, value: str) -> None:
        value = str(value).strip()
        if not value:
            raise ValueError("A person's name cannot be empty.")
        self._full_name = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        value = str(value or "").strip().lower()
        self._email = value

    @property
    @abstractmethod
    def role(self) -> str:
        """Return the user-facing role for this person type."""

    @abstractmethod
    def display_identity(self) -> str:
        """Return a role-specific label for lists and summaries."""
