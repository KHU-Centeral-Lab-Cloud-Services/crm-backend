from rest_framework.permissions import BasePermission, SAFE_METHODS

from labs_customer_service.constant import LAB_EXPERT, ADMIN, CUSTOMER


class ServicePermission(BasePermission):

    def has_permission(self, request, view):
        user = request.user

        if not user.is_authenticated:
            return False

        groups = set(
            user.groups.values_list("name", flat=True)
        )

        if ADMIN in groups:
            return True

        if LAB_EXPERT in groups:
            return hasattr(user, "labexpertprofile")

        if CUSTOMER in groups:
            return (
                request.method in SAFE_METHODS
                and hasattr(user, "customerprofile")
            )

        return False