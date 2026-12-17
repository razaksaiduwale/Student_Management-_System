from django.shortcuts import render
from students.models import Student
def home(request):
    students = Student.objects.all()
    return render(request, 'home.html', {'students': students})