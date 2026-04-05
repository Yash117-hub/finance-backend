
from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    
    message = "Admin role required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsAnalystOrAbove(BasePermission):
   
    message = "Analyst role or above required."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_analyst)


class IsActiveUser(BasePermission):
  
    message = "Your account has been deactivated."

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_active)
