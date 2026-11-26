from django.db import models
class Student(models.Model):
    student_id=models.CharField(max_length=30,unique=True)
    first_name=models.CharField(max_length=80)
    last_name=models.CharField(max_length=80)
    email=models.EmailField()
    phone=models.CharField(max_length=30,blank=True)
    birth_date=models.DateField(null=True,blank=True)
    address=models.TextField(blank=True)
    program=models.CharField(max_length=100)
    year=models.PositiveSmallIntegerField(choices=[(i,f'Year {i}') for i in range(1,5)])
    section=models.CharField(max_length=20)
    previous_school=models.CharField(max_length=150,blank=True)
    guardian=models.CharField(max_length=100,blank=True)
    status=models.CharField(max_length=20,choices=[('Enrolled','Enrolled'),('Pending','Pending')],default='Enrolled')
    class Meta:
        ordering=['last_name','first_name']
    def __str__(self): return f'{self.first_name} {self.last_name}'
