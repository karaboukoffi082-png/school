"""
Template-rendering views for Smart School ERP.

These views serve the HTML pages for the school management interface.
Authentication is handled client-side via JWT tokens stored in localStorage.
"""

from django.shortcuts import render


# ── Public pages ────────────────────────────────────────────────────────

def login_page(request):
    return render(request, 'login.html', {'hide_sidebar': True})


def register_page(request):
    return render(request, 'register.html', {'hide_sidebar': True})


# ── Dashboard ───────────────────────────────────────────────────────────

def dashboard(request):
    return render(request, 'dashboard.html')


# ── Students ────────────────────────────────────────────────────────────

def students_list(request):
    return render(request, 'students/list.html')


def students_detail(request, pk):
    return render(request, 'students/detail.html', {'student_id': pk})


def students_create(request):
    return render(request, 'students/form.html')


def students_edit(request, pk):
    return render(request, 'students/form.html', {'student_id': pk})


# ── Classes ─────────────────────────────────────────────────────────────

def classes_list(request):
    return render(request, 'classes/list.html')


def classes_detail(request, pk):
    return render(request, 'classes/detail.html', {'class_id': pk})


def classes_create(request):
    return render(request, 'classes/form.html')


def classes_edit(request, pk):
    return render(request, 'classes/form.html', {'class_id': pk})


# ── Teachers ────────────────────────────────────────────────────────────

def teachers_list(request):
    return render(request, 'teachers/list.html')


def teachers_detail(request, pk):
    return render(request, 'teachers/detail.html', {'teacher_id': pk})


def teachers_create(request):
    return render(request, 'teachers/form.html')


def teachers_edit(request, pk):
    return render(request, 'teachers/form.html', {'teacher_id': pk})


# ── Subjects ────────────────────────────────────────────────────────────

def subjects_list(request):
    return render(request, 'subjects/list.html')


def subjects_create(request):
    return render(request, 'subjects/form.html')


def subjects_edit(request, pk):
    return render(request, 'subjects/form.html', {'subject_id': pk})


# ── Timetable ───────────────────────────────────────────────────────────

def timetable(request):
    return render(request, 'timetable/index.html')


# ── Attendance ──────────────────────────────────────────────────────────

def attendance_index(request):
    return render(request, 'attendance/index.html')


def attendance_report(request):
    return render(request, 'attendance/report.html')


# ── Grades ──────────────────────────────────────────────────────────────

def grades_index(request):
    return render(request, 'grades/index.html')


def grades_report(request):
    return render(request, 'grades/report.html')


# ── Exams ───────────────────────────────────────────────────────────────

def exams_index(request):
    return render(request, 'exams/index.html')


# ── Bulletins ───────────────────────────────────────────────────────────

def bulletins_index(request):
    return render(request, 'bulletins/index.html')


def bulletins_view(request, pk):
    return render(request, 'bulletins/view.html', {'bulletin_id': pk})


# ── Finance ─────────────────────────────────────────────────────────────

def finance_index(request):
    return render(request, 'finance/index.html')


# ── Library ─────────────────────────────────────────────────────────────

def library_index(request):
    return render(request, 'library/index.html')


# ── Discipline ──────────────────────────────────────────────────────────

def discipline_index(request):
    return render(request, 'discipline/index.html')


# ── Activities ──────────────────────────────────────────────────────────

def activities_list(request):
    return render(request, 'activities/list.html')


# ── Communication ───────────────────────────────────────────────────────

def communication_index(request):
    return render(request, 'communication/index.html')


# ── Documents ───────────────────────────────────────────────────────────

def documents_index(request):
    return render(request, 'documents/index.html')


# ── Permissions ─────────────────────────────────────────────────────────

def permissions_index(request):
    return render(request, 'permissions/index.html')
