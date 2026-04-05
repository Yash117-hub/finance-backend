from rest_framework import generics, status
from rest_framework.response import Response

from apps.users.permissions import IsAdmin, IsAnalystOrAbove, IsActiveUser
from .models import FinancialRecord
from .serializers import FinancialRecordSerializer
from .filters import FinancialRecordFilter


def _active_records():
    return FinancialRecord.objects.filter(is_deleted=False).select_related("created_by")


class FinancialRecordListCreateView(generics.ListCreateAPIView):
    
    serializer_class = FinancialRecordSerializer
    filterset_class = FinancialRecordFilter
    search_fields = ["description", "category"]
    ordering_fields = ["date", "amount", "created_at"]
    ordering = ["-date"]

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsActiveUser(), IsAnalystOrAbove()]
        return [IsActiveUser()]

    def get_queryset(self):
        return _active_records()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        record = serializer.save()
        return Response(
            {"success": True, "message": "Record created.", "data": serializer.data},
            status=status.HTTP_201_CREATED,
        )

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page if page is not None else qs, many=True)
        if page is not None:
            return self.get_paginated_response({"success": True, "data": serializer.data})
        return Response({"success": True, "data": serializer.data})


class FinancialRecordDetailView(generics.RetrieveUpdateDestroyAPIView):
   
    serializer_class = FinancialRecordSerializer

    def get_permissions(self):
        method = self.request.method
        if method == "DELETE":
            return [IsActiveUser(), IsAdmin()]
        if method in ("PUT", "PATCH"):
            return [IsActiveUser(), IsAnalystOrAbove()]
        return [IsActiveUser()]

    def get_queryset(self):
        return _active_records()

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        return Response({"success": True, "data": serializer.data})

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"success": True, "message": "Record updated.", "data": serializer.data})

    def destroy(self, request, *args, **kwargs):
        """Soft delete — sets is_deleted=True instead of removing the row."""
        instance = self.get_object()
        instance.is_deleted = True
        instance.save()
        return Response({"success": True, "message": "Record deleted."})
