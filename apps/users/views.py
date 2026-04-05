from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import (
    UserCreateSerializer,
    UserUpdateSerializer,
    UserReadSerializer,
    LoginSerializer,
)
from .permissions import IsAdmin, IsActiveUser


class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        return Response({
            "success": True,
            "message": "Login successful.",
            "data": {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserReadSerializer(user).data,
            },
        })




class UserListCreateView(generics.ListCreateAPIView):
  
    permission_classes = [IsActiveUser, IsAdmin]
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return UserCreateSerializer
        return UserReadSerializer

    def create(self, request, *args, **kwargs):
        serializer = UserCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"success": True, "message": "User created.", "data": UserReadSerializer(user).data},
            status=status.HTTP_201_CREATED,
        )

    def list(self, request, *args, **kwargs):
        qs = self.get_queryset()
        serializer = UserReadSerializer(qs, many=True)
        return Response({"success": True, "data": serializer.data})


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    
    permission_classes = [IsActiveUser, IsAdmin]
    queryset = User.objects.all()

    def get_serializer_class(self):
        if self.request.method in ("PUT", "PATCH"):
            return UserUpdateSerializer
        return UserReadSerializer

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", True)
        instance = self.get_object()
        serializer = UserUpdateSerializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"success": True, "message": "User updated.", "data": UserReadSerializer(instance).data}
        )

    def destroy(self, request, *args, **kwargs):
       
        instance = self.get_object()
        if instance == request.user:
            return Response(
                {"success": False, "message": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        instance.is_active = False
        instance.save()
        return Response({"success": True, "message": "User deactivated."})


class MeView(APIView):
   
    permission_classes = [IsActiveUser]

    def get(self, request):
        return Response({
            "success": True,
            "data": UserReadSerializer(request.user).data,
        })
