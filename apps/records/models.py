from django.db import models
from django.conf import settings


class RecordType(models.TextChoices):
    INCOME = "income", "Income"
    EXPENSE = "expense", "Expense"


class Category(models.TextChoices):
    SALARY = "salary", "Salary"
    FREELANCE = "freelance", "Freelance"
    INVESTMENT = "investment", "Investment"
    RENT = "rent", "Rent"
    UTILITIES = "utilities", "Utilities"
    FOOD = "food", "Food & Dining"
    TRANSPORT = "transport", "Transport"
    HEALTHCARE = "healthcare", "Healthcare"
    EDUCATION = "education", "Education"
    ENTERTAINMENT = "entertainment", "Entertainment"
    TAXES = "taxes", "Taxes"
    OTHER = "other", "Other"


class FinancialRecord(models.Model):
    """A single financial transaction entry."""
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="records",
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    record_type = models.CharField(max_length=10, choices=RecordType.choices)
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.OTHER)
    date = models.DateField()
    description = models.TextField(blank=True, default="")
    is_deleted = models.BooleanField(default=False) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-created_at"]

    def __str__(self):
        return f"[{self.record_type.upper()}] {self.category} — {self.amount}"
