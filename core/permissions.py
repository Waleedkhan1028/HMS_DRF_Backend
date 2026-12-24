from rest_framework import permissions


class HasRole(permissions.BasePermission):
    allowed_roles = ()

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in self.allowed_roles
        )


class IsAdmin(HasRole):
    allowed_roles = ('ADMIN',)


class IsDoctorOrAdmin(HasRole):
    allowed_roles = ('DOCTOR', 'ADMIN')


class IsPharmacistOrAdmin(HasRole):
    allowed_roles = ('PHARMACIST', 'ADMIN')


class IsLabTechOrAdmin(HasRole):
    allowed_roles = ('LAB_TECH', 'ADMIN')
