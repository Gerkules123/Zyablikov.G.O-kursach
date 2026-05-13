from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    """
    Читать могут все.
    Изменять только владелец.
    """

    def has_object_permission(self, request, view, obj):
        # GET, HEAD, OPTIONS
        if request.method in SAFE_METHODS:
            return True

        return obj.owner == request.user