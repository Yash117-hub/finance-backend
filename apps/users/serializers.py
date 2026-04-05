from django.contrib.auth import authenticate
from rest_framework import serializers
from .models import User, Role


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role", "password", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_role(self, value):
        if value not in Role.values:
            raise serializers.ValidationError(f"Role must be one of: {', '.join(Role.values)}.")
        return value

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["full_name", "role", "is_active"]

    def validate_role(self, value):
        if value not in Role.values:
            raise serializers.ValidationError(f"Role must be one of: {', '.join(Role.values)}.")
        return value


class UserReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role", "is_active", "created_at", "updated_at"]


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["email"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("This account has been deactivated.")
        attrs["user"] = user
        return attrs
