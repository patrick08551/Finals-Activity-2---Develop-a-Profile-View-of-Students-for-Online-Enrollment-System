from django.contrib.auth.forms import AuthenticationForm, UserCreationForm


class AccessibleAuthMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            described_by = [f'id_{name}_help', f'id_{name}_errors']
            if name == 'password1':
                described_by.append('password-requirements')
            field.widget.attrs.update({'aria-describedby': ' '.join(described_by)})
            if self.is_bound and name in self.errors:
                field.widget.attrs['aria-invalid'] = 'true'


class RegistrationForm(AccessibleAuthMixin, UserCreationForm):
    pass


class LoginForm(AccessibleAuthMixin, AuthenticationForm):
    pass
