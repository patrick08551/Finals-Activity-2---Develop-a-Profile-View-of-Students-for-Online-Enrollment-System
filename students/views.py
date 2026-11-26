from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db.models import Q
from django import forms
from .models import Student
from .forms import RegistrationForm, LoginForm
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import get_default_password_validators
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
class StudentForm(forms.ModelForm):
    class Meta:
        model=Student
        fields='__all__'
        widgets={'birth_date':forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),'address':forms.Textarea(attrs={'rows':3})}
def home(request): return render(request,'home.html')

class PortalLoginView(LoginView):
    template_name = 'auth.html'
    authentication_form = LoginForm

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Signed in successfully. Welcome back!')
        return response

def register(request):
    form=RegistrationForm(request.POST if request.method == 'POST' else None)
    if request.method=='POST' and form.is_valid():
        form.save()
        messages.success(request, 'Account created successfully! You can now sign in.')
        return redirect('login')
    return render(request,'auth.html',{'form':form,'register':True})

@require_POST
@never_cache
def password_check(request):
    user = get_user_model()(username=request.POST.get('username', '')[:150])
    password = request.POST.get('password', '')
    if len(password) > 4096:
        return JsonResponse({'error': 'Password is too long.'}, status=400)
    checks = []
    for validator in get_default_password_validators():
        try:
            validator.validate(password, user)
            valid = bool(password)
        except ValidationError:
            valid = False
        checks.append({'label': validator.get_help_text(), 'valid': valid})
    return JsonResponse({'checks': checks})
@login_required
def dashboard(request):
    if not request.user.is_staff: return render(request,'pending.html')
    qs=Student.objects.all(); q=request.GET.get('q',''); year=request.GET.get('year',''); section=request.GET.get('section','')
    results=qs.filter(Q(first_name__icontains=q)|Q(last_name__icontains=q)|Q(student_id__icontains=q)|Q(program__icontains=q))
    if year in ['1','2','3','4']: results=results.filter(year=int(year))
    if section: results=results.filter(section__iexact=section)
    return render(request,'dashboard.html',{'students':results,'total':qs.count(),'enrolled':qs.filter(status='Enrolled').count(),'pending':qs.filter(status='Pending').count(),'q':q,'year':year,'section':section,'years':['1','2','3','4']})
def staff(request):
    if not request.user.is_staff: raise PermissionDenied
@login_required
def detail(request,pk):
    staff(request); return render(request,'detail.html',{'s':get_object_or_404(Student,pk=pk)})
@login_required
def edit(request,pk=None):
    staff(request); s=get_object_or_404(Student,pk=pk) if pk else None
    form=StudentForm(request.POST or None,instance=s)
    if request.method=='POST' and form.is_valid(): return redirect('detail',pk=form.save().pk)
    return render(request,'edit.html',{'form':form,'s':s})
@login_required
def delete(request,pk):
    staff(request); s=get_object_or_404(Student,pk=pk)
    if request.method=='POST': s.delete(); return redirect('dashboard')
    return render(request,'delete.html',{'s':s})
