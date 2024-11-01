from rest_framework import permissions

class IsPharmacyManager(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.user_type == 'PM' 


class IsPharmacist(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.user_type == 'PH' 


class IsTechnicianOrCashier(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.user_type in ['TC']