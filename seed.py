
import os, sys, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from apps.users.models import User, Role
from apps.records.models import FinancialRecord, RecordType, Category
from datetime import date, timedelta
import random

users_data = [
    {"email": "admin@finance.dev",   "full_name": "Yash_Admin",   "role": Role.ADMIN,   "password": "admin1234"},
    {"email": "analyst@finance.dev", "full_name": "Uyash analyst",   "role": Role.ANALYST, "password": "analyst1234"},
    {"email": "viewer@finance.dev",  "full_name": "Yash Viewer",  "role": Role.VIEWER,  "password": "viewer1234"},
]

created_users = []
for u in users_data:
    obj, created = User.objects.get_or_create(email=u["email"], defaults={
        "full_name": u["full_name"], "role": u["role"]
    })
    if created:
        obj.set_password(u["password"])
        obj.save()
    created_users.append(obj)
    status = "created" if created else "exists"
    print(f"  [{status}] {u['role'].upper()}: {u['email']} / {u['password']}")


admin_user = User.objects.get(email="admin@finance.dev")

income_cats  = [Category.SALARY, Category.FREELANCE, Category.INVESTMENT]
expense_cats = [Category.RENT, Category.UTILITIES, Category.FOOD,
                Category.TRANSPORT, Category.HEALTHCARE, Category.ENTERTAINMENT]

records_created = 0
today = date.today()
for i in range(60):
    rec_date = today - timedelta(days=random.randint(0, 180))
    is_income = random.random() > 0.45
    FinancialRecord.objects.create(
        created_by=admin_user,
        amount=round(random.uniform(50, 5000), 2),
        record_type=RecordType.INCOME if is_income else RecordType.EXPENSE,
        category=random.choice(income_cats if is_income else expense_cats),
        date=rec_date,
        description=f"Auto-seeded record #{i+1}",
    )
    records_created += 1

print(f"\n  Seeded {records_created} financial records.")
print("\nReady to test! Run: python manage.py runserver")
