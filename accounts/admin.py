from django.contrib import admin

from .models import CustomUser, ParentProfile, TeacherProfile, RolePermission


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = (
        'username', 'first_name', 'last_name', 'email',
        'role', 'matricule', 'phone', 'sexe', 'is_active',
    )
    list_filter = ('role', 'sexe', 'is_active', 'is_staff')
    search_fields = (
        'username', 'first_name', 'last_name', 'email', 'matricule',
    )
    ordering = ('-created_at',)
    list_editable = ('is_active',)


class ParentProfileInline(admin.TabularInline):
    model = ParentProfile
    extra = 0
    raw_id_fields = ('parent', 'eleve')


@admin.register(ParentProfile)
class ParentProfileAdmin(admin.ModelAdmin):
    list_display = ('parent', 'eleve', 'relation')
    list_filter = ('relation',)
    search_fields = (
        'parent__first_name', 'parent__last_name',
        'eleve__first_name', 'eleve__last_name',
    )
    raw_id_fields = ('parent', 'eleve')


@admin.register(TeacherProfile)
class TeacherProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialite', 'grade', 'date_embauche')
    list_filter = ('grade',)
    search_fields = (
        'user__first_name', 'user__last_name', 'specialite',
    )
    raw_id_fields = ('user',)


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    list_display = ('role', 'module', 'can_view', 'can_create', 'can_edit', 'can_delete')
    list_filter = ('role', 'module')
    list_editable = ('can_view', 'can_create', 'can_edit', 'can_delete')
    ordering = ('role', 'module')

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.role == 'super_admin':
            return ('role', 'module', 'can_view', 'can_create', 'can_edit', 'can_delete')
        return ()
