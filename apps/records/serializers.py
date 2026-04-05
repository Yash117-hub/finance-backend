from rest_framework import serializers
from .models import FinancialRecord, RecordType, Category


class FinancialRecordSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(
        source="created_by.full_name", read_only=True, default=None
    )

    class Meta:
        model = FinancialRecord
        fields = [
            "id",
            "amount",
            "record_type",
            "category",
            "date",
            "description",
            "created_by",
            "created_by_name",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_by_name", "created_at", "updated_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Amount must be greater than zero.")
        return value

    def validate_record_type(self, value):
        if value not in RecordType.values:
            raise serializers.ValidationError(
                f"record_type must be one of: {', '.join(RecordType.values)}."
            )
        return value

    def validate_category(self, value):
        if value not in Category.values:
            raise serializers.ValidationError(
                f"category must be one of: {', '.join(Category.values)}."
            )
        return value

    def create(self, validated_data):
        validated_data["created_by"] = self.context["request"].user
        return super().create(validated_data)
