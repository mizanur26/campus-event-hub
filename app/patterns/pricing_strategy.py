"""Behavioral Pattern: Strategy for interchangeable ticket pricing and discounts."""

from __future__ import annotations

from abc import ABC, abstractmethod


class PricingStrategy(ABC):
    """Abstract strategy for calculating total registration price."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Identifier name of the pricing strategy."""

    @abstractmethod
    def calculate_total(self, unit_price: float, quantity: int) -> float:
        """Return final payable total for the given unit price and quantity."""


class RegularPricing(PricingStrategy):
    @property
    def name(self) -> str:
        return "regular"

    def calculate_total(self, unit_price: float, quantity: int) -> float:
        return round(unit_price * quantity, 2)


class EarlyBirdPricing(PricingStrategy):
    DISCOUNT_RATE = 0.15

    @property
    def name(self) -> str:
        return "early_bird"

    def calculate_total(self, unit_price: float, quantity: int) -> float:
        subtotal = unit_price * quantity
        return round(subtotal * (1.0 - self.DISCOUNT_RATE), 2)


class StudentDiscountPricing(PricingStrategy):
    DISCOUNT_RATE = 0.25
    MAX_DISCOUNT_AMOUNT = 500.0

    @property
    def name(self) -> str:
        return "student"

    def calculate_total(self, unit_price: float, quantity: int) -> float:
        subtotal = unit_price * quantity
        discount = min(subtotal * self.DISCOUNT_RATE, self.MAX_DISCOUNT_AMOUNT)
        return round(subtotal - discount, 2)


class GroupDiscountPricing(PricingStrategy):
    MIN_GROUP_SIZE = 5
    DISCOUNT_RATE = 0.25

    @property
    def name(self) -> str:
        return "group"

    def calculate_total(self, unit_price: float, quantity: int) -> float:
        subtotal = unit_price * quantity
        if quantity >= self.MIN_GROUP_SIZE:
            return round(subtotal * (1.0 - self.DISCOUNT_RATE), 2)
        return round(subtotal, 2)


class PricingContext:
    """Selects and executes a PricingStrategy at runtime."""

    _strategies: dict[str, PricingStrategy] = {
        "regular": RegularPricing(),
        "early_bird": EarlyBirdPricing(),
        "student": StudentDiscountPricing(),
        "group": GroupDiscountPricing(),
    }

    @classmethod
    def resolve(cls, strategy_name: str) -> PricingStrategy:
        strategy = cls._strategies.get(strategy_name.lower())
        if strategy is None:
            raise ValueError(f"Unknown pricing strategy: {strategy_name}")
        return strategy

    @classmethod
    def compute(cls, strategy_name: str, unit_price: float, quantity: int) -> float:
        if unit_price < 0 or quantity <= 0:
            raise ValueError("Unit price must be >= 0 and quantity must be > 0.")
        strategy = cls.resolve(strategy_name)
        return strategy.calculate_total(unit_price, quantity)
