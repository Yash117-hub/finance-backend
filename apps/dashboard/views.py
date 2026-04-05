from decimal import Decimal
from datetime import date, timedelta
from django.db.models import Sum, Count, Q
from django.db.models.functions import TruncMonth, TruncWeek
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.permissions import IsActiveUser, IsAnalystOrAbove
from apps.records.models import FinancialRecord, RecordType


def _records():
    return FinancialRecord.objects.filter(is_deleted=False)


class DashboardSummaryView(APIView):
   
    permission_classes = [IsActiveUser]

    def get(self, request):
        qs = _records()

        totals = qs.aggregate(
            total_income=Sum("amount", filter=Q(record_type=RecordType.INCOME)),
            total_expenses=Sum("amount", filter=Q(record_type=RecordType.EXPENSE)),
            total_records=Count("id"),
        )

        income = totals["total_income"] or Decimal("0.00")
        expenses = totals["total_expenses"] or Decimal("0.00")
        net = income - expenses

        return Response({
            "success": True,
            "data": {
                "total_income": str(income),
                "total_expenses": str(expenses),
                "net_balance": str(net),
                "total_records": totals["total_records"],
            },
        })


class CategoryBreakdownView(APIView):
  
    permission_classes = [IsActiveUser, IsAnalystOrAbove]

    def get(self, request):
        qs = _records()

        rows = (
            qs.values("category", "record_type")
            .annotate(total=Sum("amount"), count=Count("id"))
            .order_by("category", "record_type")
        )

      
        summary = {}
        for row in rows:
            cat = row["category"]
            if cat not in summary:
                summary[cat] = {"income": "0.00", "expense": "0.00", "net": "0.00", "count": 0}
            summary[cat][row["record_type"]] = str(row["total"])
            summary[cat]["count"] += row["count"]

        
        for cat, data in summary.items():
            net = Decimal(data["income"]) - Decimal(data["expense"])
            data["net"] = str(net)

        return Response({"success": True, "data": summary})


class MonthlyTrendView(APIView):
  
    permission_classes = [IsActiveUser, IsAnalystOrAbove]

    def get(self, request):
        try:
            months = max(1, min(int(request.query_params.get("months", 6)), 24))
        except (ValueError, TypeError):
            months = 6

        since = date.today().replace(day=1) - timedelta(days=30 * (months - 1))
        qs = _records().filter(date__gte=since)

        rows = (
            qs.annotate(month=TruncMonth("date"))
            .values("month", "record_type")
            .annotate(total=Sum("amount"))
            .order_by("month", "record_type")
        )

        
        months_map = {}
        for row in rows:
            key = row["month"].strftime("%Y-%m")
            if key not in months_map:
                months_map[key] = {"month": key, "income": "0.00", "expense": "0.00", "net": "0.00"}
            months_map[key][row["record_type"]] = str(row["total"])

        for data in months_map.values():
            net = Decimal(data["income"]) - Decimal(data["expense"])
            data["net"] = str(net)

        return Response({
            "success": True,
            "data": sorted(months_map.values(), key=lambda x: x["month"]),
        })


class WeeklyTrendView(APIView):
   
    permission_classes = [IsActiveUser, IsAnalystOrAbove]

    def get(self, request):
        try:
            weeks = max(1, min(int(request.query_params.get("weeks", 8)), 52))
        except (ValueError, TypeError):
            weeks = 8

        since = date.today() - timedelta(weeks=weeks)
        qs = _records().filter(date__gte=since)

        rows = (
            qs.annotate(week=TruncWeek("date"))
            .values("week", "record_type")
            .annotate(total=Sum("amount"))
            .order_by("week", "record_type")
        )

        weeks_map = {}
        for row in rows:
            key = row["week"].strftime("%Y-W%W")
            if key not in weeks_map:
                weeks_map[key] = {"week": key, "income": "0.00", "expense": "0.00", "net": "0.00"}
            weeks_map[key][row["record_type"]] = str(row["total"])

        for data in weeks_map.values():
            net = Decimal(data["income"]) - Decimal(data["expense"])
            data["net"] = str(net)

        return Response({
            "success": True,
            "data": sorted(weeks_map.values(), key=lambda x: x["week"]),
        })


class RecentActivityView(APIView):
   
    permission_classes = [IsActiveUser]

    def get(self, request):
        from apps.records.serializers import FinancialRecordSerializer

        try:
            limit = max(1, min(int(request.query_params.get("limit", 10)), 50))
        except (ValueError, TypeError):
            limit = 10

        records = _records().select_related("created_by")[:limit]
        serializer = FinancialRecordSerializer(records, many=True, context={"request": request})
        return Response({"success": True, "data": serializer.data})
