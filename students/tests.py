from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Student
class PortalTests(TestCase):
    def setUp(self):
        self.admin=get_user_model().objects.create_user('staff',password='StrongDemo123!',is_staff=True)
        self.regular=get_user_model().objects.create_user('regular',password='StrongDemo123!')
        self.s=Student.objects.create(student_id='T1',first_name='Demo',last_name='Student',email='demo@example.com',program='IT',year=3,section='A')
    def test_access(self):
        self.assertEqual(self.client.get(reverse('dashboard')).status_code,302)
        self.client.force_login(self.regular)
        self.assertEqual(self.client.get(reverse('detail',args=[self.s.pk])).status_code,403)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(reverse('dashboard')), 'Demo Student')
        self.assertContains(self.client.get(reverse('detail',args=[self.s.pk])), 'Academic background')
    def test_register(self):
        r=self.client.post(reverse('register'),{'username':'newuser','password1':'UniquePass123!','password2':'UniquePass123!'})
        self.assertRedirects(r,reverse('login'))
        self.assertFalse(get_user_model().objects.get(username='newuser').is_staff)
    def test_crud(self):
        self.client.force_login(self.admin)
        data={'student_id':'T2','first_name':'New','last_name':'Student','email':'new@example.com','program':'IT','year':2,'section':'B','status':'Pending'}
        self.assertEqual(self.client.post(reverse('add'),data).status_code,302)
        s=Student.objects.get(student_id='T2'); data['first_name']='Edited'
        self.assertEqual(self.client.post(reverse('edit',args=[s.pk]),data).status_code,302)
        s.refresh_from_db(); self.assertEqual(s.first_name,'Edited')
        self.client.post(reverse('delete',args=[s.pk])); self.assertFalse(Student.objects.filter(pk=s.pk).exists())

    def test_registered_user_can_log_in_and_out(self):
        self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'UniquePass123!',
            'password2': 'UniquePass123!',
        })
        response = self.client.post(reverse('login'), {
            'username': 'newuser', 'password': 'UniquePass123!',
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertContains(self.client.get(reverse('dashboard')), 'pending')
        self.assertRedirects(self.client.post(reverse('logout')), reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invalid_login_shows_error(self):
        response = self.client.post(reverse('login'), {
            'username': 'regular', 'password': 'incorrect-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_invalid_registration_does_not_create_user(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'password1': 'UniquePass123!',
            'password2': 'DifferentPass123!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('password2', response.context['form'].errors)
        self.assertFalse(get_user_model().objects.filter(username='newuser').exists())

    def test_live_password_checks_use_signup_validators(self):
        url = reverse('password_check')
        self.assertEqual(self.client.get(url).status_code, 405)
        response = self.client.post(url, {'username': 'newuser', 'password': '1234567'})
        checks = response.json()['checks']
        self.assertFalse(checks[1]['valid'])
        self.assertFalse(checks[2]['valid'])
        self.assertFalse(checks[3]['valid'])
        self.assertIn('no-store', response.headers['Cache-Control'])
        response = self.client.post(url, {'username': 'newuser', 'password': 'UniquePass123!'})
        self.assertTrue(all(check['valid'] for check in response.json()['checks']))
        response = self.client.post(url, {'username': 'UniquePass123', 'password': 'UniquePass123!'})
        self.assertFalse(response.json()['checks'][0]['valid'])

    def test_auth_errors_are_visible_and_accessible(self):
        response = self.client.post(reverse('register'), {
            'username': 'regular', 'password1': 'short', 'password2': 'different',
        })
        self.assertContains(response, 'role="alert"')
        self.assertContains(response, 'aria-invalid="true"')
        self.assertContains(response, 'id_password2_errors')
        self.assertContains(response, 'aria-label="Show password confirmation"')
        response = self.client.post(reverse('login'), {
            'username': 'regular', 'password': 'wrong',
        })
        self.assertContains(response, 'Unable to sign in')
        self.assertContains(response, 'role="alert"')

    def test_success_notifications_follow_authentication(self):
        response = self.client.post(reverse('register'), {
            'username': 'celebrate', 'password1': 'UniquePass123!',
            'password2': 'UniquePass123!',
        }, follow=True)
        self.assertContains(response, 'Account created successfully!')
        self.assertContains(response, 'success-seal')
        self.assertNotContains(self.client.get(reverse('login')), 'Account created successfully!')
        response = self.client.post(reverse('login'), {
            'username': 'celebrate', 'password': 'UniquePass123!',
        }, follow=True)
        self.assertContains(response, 'Signed in successfully. Welcome back!')
        self.assertNotContains(response, 'Online Enrollment System')
        self.assertNotContains(self.client.get(reverse('dashboard')), 'Signed in successfully.')

    def test_failed_login_has_no_success_notification(self):
        response = self.client.post(reverse('login'), {
            'username': 'regular', 'password': 'incorrect',
        }, follow=True)
        self.assertNotContains(response, 'success-seal')
