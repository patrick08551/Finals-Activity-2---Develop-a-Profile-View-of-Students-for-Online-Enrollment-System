from django.core.management.base import BaseCommand
from students.models import Student
class Command(BaseCommand):
    help='Create fictional demonstration records'
    def handle(self,*args,**kwargs):
        for i,(first,last,program,year,section,status) in enumerate([('Andrea','Cruz','BS Information Technology',3,'A','Enrolled'),('Gabriel','Reyes','BS Information Technology',3,'A','Enrolled'),('Isabel','Santos','BS Computer Science',2,'B','Pending'),('Marco','Villanueva','BS Information Technology',3,'A','Enrolled'),('Sofia','Garcia','BS Business Administration',1,'C','Enrolled')],1):
            Student.objects.get_or_create(student_id=f'2026-{i:04}',defaults=dict(first_name=first,last_name=last,email=f'student{i}@example.com',program=program,year=year,section=section,status=status,previous_school='Sample National High School',address='Lucena City (sample)'))
        self.stdout.write(self.style.SUCCESS('Demo records ready.'))
