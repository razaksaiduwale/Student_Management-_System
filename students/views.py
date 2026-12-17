import re
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
import csv #For CSV export
from django.http import HttpResponse
from .models import Student
from django.core.paginator import Paginator
from django.db.models import Q


def user_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        return render(request, 'login.html', {'error': 'Invalid username or password'})
    return render(request, 'login.html')


def signup(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            return render(request, 'signup.html', {'error': 'Passwords do not match'})

        if User.objects.filter(username=username).exists():
            return render(request, 'signup.html', {'error': 'Username already taken'})

        if User.objects.filter(email=email).exists():
            return render(request, 'signup.html', {'error': 'Email already registered'})

        User.objects.create_user(username=username, email=email, password=password)
        messages.success(request, 'Account created! Please login.')
        return redirect('login')

    return render(request, 'signup.html')


def user_logout(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
@login_required(login_url='login')
def add_student(request):
    if request.method == 'POST':
        # Data get karo
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        age = request.POST.get('age', '').strip()
        email = request.POST.get('email', '').strip()
        branch = request.POST.get('branch', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        total_fees = request.POST.get('total_fees', '0').strip() or '0'
        fees_paid = request.POST.get('fees_paid', '0').strip() or '0'
        photo = request.FILES.get('photo')

        # ===== VALIDATIONS =====
        errors = []

        # 1. Name validation
        if not first_name or not re.match(r'^[A-Za-z\s]+$', first_name):
            errors.append('First name must contain only letters.')
        if not last_name or not re.match(r'^[A-Za-z\s]+$', last_name):
            errors.append('Last name must contain only letters.')

        # 2. Age validation
        try:
            age_int = int(age)
            if age_int < 5 or age_int > 100:
                errors.append('Age must be between 5 and 100.')
        except (ValueError, TypeError):
            errors.append('Age must be a valid number.')

        # 3. Email validation
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            errors.append('Please enter a valid email address.')
        elif Student.objects.filter(email=email).exists():
            errors.append('A student with this email already exists.')

        # 4. Phone validation
        if phone_number:
            if not re.match(r'^\d{10}$', phone_number):
                errors.append('Phone number must be exactly 10 digits.')

        # 5. Photo validation
        if not photo:
            errors.append('Photo is required.')
        else:
            if photo.size > 2 * 1024 * 1024:
                errors.append('Photo size must be less than 2MB.')
            if not photo.content_type in ['image/jpeg', 'image/jpg', 'image/png']:
                errors.append('Only JPG and PNG images are allowed.')

        # 6. Fees validation
        try:
            total_fees_val = float(total_fees)
            fees_paid_val = float(fees_paid)
            if total_fees_val < 0 or fees_paid_val < 0:
                errors.append('Fees cannot be negative.')
            if fees_paid_val > total_fees_val:
                errors.append('Fees paid cannot be greater than total fees.')
        except (ValueError, TypeError):
            errors.append('Fees must be valid numbers.')

        # if there are errors, return to the form with error messages and previously entered data
        if errors:
            return render(request, 'add_student.html', {
                'errors': errors,
                'form_data': request.POST,
            })

        # if it passes all validations, save the student
        Student.objects.create(
            first_name=first_name,
            last_name=last_name,
            age=age_int,
            email=email,
            branch=branch,
            phone_number=phone_number,
            total_fees=total_fees_val,
            fees_paid=fees_paid_val,
            photo=photo,
        )
        messages.success(request, 'Student added successfully.')
        return redirect('home')

    return render(request, 'add_student.html')



@login_required(login_url='login')
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        # Data get karo
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        age = request.POST.get('age', '').strip()
        email = request.POST.get('email', '').strip()
        branch = request.POST.get('branch', '').strip()
        phone_number = request.POST.get('phone_number', '').strip()
        total_fees = request.POST.get('total_fees', '0').strip() or '0'
        fees_paid = request.POST.get('fees_paid', '0').strip() or '0'
        photo = request.FILES.get('photo')

        # ===== VALIDATIONS =====
        errors = []

        # 1. Name
        if not first_name or not re.match(r'^[A-Za-z\s]+$', first_name):
            errors.append('First name must contain only letters.')
        if not last_name or not re.match(r'^[A-Za-z\s]+$', last_name):
            errors.append('Last name must contain only letters.')

        # 2. Age
        try:
            age_int = int(age)
            if age_int < 5 or age_int > 100:
                errors.append('Age must be between 5 and 100.')
        except (ValueError, TypeError):
            errors.append('Age must be a valid number.')

        # 3. Email (unique check except current student)
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            errors.append('Please enter a valid email address.')
        elif Student.objects.filter(email=email).exclude(id=student.id).exists():
            errors.append('A student with this email already exists.')

        # 4. Phone
        if phone_number:
            if not re.match(r'^\d{10}$', phone_number):
                errors.append('Phone number must be exactly 10 digits.')

        # 5. Photo (if new photo is uploaded, validate it; else keep the old one)
        if photo:
            if photo.size > 2 * 1024 * 1024:
                errors.append('Photo size must be less than 2MB.')
            if not photo.content_type in ['image/jpeg', 'image/jpg', 'image/png']:
                errors.append('Only JPG and PNG images are allowed.')

        # 6. Fees
        try:
            total_fees_val = float(total_fees)
            fees_paid_val = float(fees_paid)
            if total_fees_val < 0 or fees_paid_val < 0:
                errors.append('Fees cannot be negative.')
            if fees_paid_val > total_fees_val:
                errors.append('Fees paid cannot be greater than total fees.')
        except (ValueError, TypeError):
            errors.append('Fees must be valid numbers.')

        # Errors check
        if errors:
            return render(request, 'edit_student.html', {
                'student': student,
                'errors': errors,
            })

        # Update
        student.first_name = first_name
        student.last_name = last_name
        student.age = age_int
        student.email = email
        student.branch = branch
        student.phone_number = phone_number
        student.total_fees = total_fees_val
        student.fees_paid = fees_paid_val
        if photo:
            student.photo = photo
        student.save()

        messages.success(request, 'Student updated successfully.')
        return redirect('home')

    return render(request, 'edit_student.html', {'student': student})

@login_required(login_url='login')
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.delete()
    messages.success(request, 'Student deleted successfully.')
    return redirect('home')


@login_required(login_url='login')
def student_detail(request, id):
    student = get_object_or_404(Student, id=id)
    return render(request, 'student_detail.html', {'student': student})

# ===== HOME (with Search + Branch Filter + Pagination) =====

@login_required(login_url='login')
def home(request):
    query = request.GET.get('q', '').strip()
    branch_filter = request.GET.get('branch', '').strip()

    students = Student.objects.all().order_by('-id')

    # Search (name, email, phone, branch)
    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone_number__icontains=query) |
            Q(branch__icontains=query)
        )

    # Branch filter
    if branch_filter:
        students = students.filter(branch=branch_filter)

    # Pagination — 5 per page
    paginator = Paginator(students, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'students': page_obj,
        'page_obj': page_obj,
        'query': query,
        'branch_filter': branch_filter,
        'branch_choices': Student.objects.values_list('branch', 'branch').distinct(),
    }
    return render(request, 'home.html', context)


##For CSV export
# ===== EXPORT CSV =====

@login_required(login_url='login')
def export_students_csv(request):
    # Search filter bhi apply hoga (agar ho)
    query = request.GET.get('q', '').strip()

    students = Student.objects.all().order_by('-id')

    if query:
        students = students.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone_number__icontains=query) |
            Q(branch__icontains=query)
        )

    # CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="students.csv"'

    writer = csv.writer(response)

    # Header row
    writer.writerow([
        'ID',
        'First Name',
        'Last Name',
        'Age',
        'Email',
        'Branch',
        'Phone',
        'Total Fees',
        'Fees Paid',
        'Fees Remaining',
        'Created At',
    ])

    # Data rows
    for student in students:
        writer.writerow([
            student.id,
            student.first_name,
            student.last_name,
            student.age,
            student.email,
            student.branch,
            student.phone_number,
            student.total_fees,
            student.fees_paid,
            student.fees_remaining,
            student.created_at.strftime('%Y-%m-%d %H:%M'),
        ])
    return response

