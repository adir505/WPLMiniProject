from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class HomeAuthFlowTests(TestCase):
    def setUp(self):
        self.password = 'StrongPass123'
        self.user = User.objects.create_user(username='existing_user', password=self.password)

    def test_signup_logs_user_in_and_redirects_to_notes_list(self):
        response = self.client.post(
            reverse('signup'),
            {
                'username': 'fresh_user',
                'password1': 'FreshPass12345',
                'password2': 'FreshPass12345',
            },
        )

        self.assertRedirects(response, reverse('notes.list'))
        self.assertTrue(User.objects.filter(username='fresh_user').exists())
        self.assertEqual(self.client.session.get('_auth_user_id'), str(User.objects.get(username='fresh_user').pk))

    def test_authenticated_user_is_redirected_away_from_signup(self):
        self.client.login(username='existing_user', password=self.password)

        response = self.client.get(reverse('signup'))

        self.assertRedirects(response, reverse('notes.list'))

    def test_logout_via_post_clears_the_session(self):
        self.client.login(username='existing_user', password=self.password)

        response = self.client.post(reverse('logout'))

        self.assertRedirects(response, reverse('home'))
        self.assertIsNone(self.client.session.get('_auth_user_id'))

    def test_login_page_shows_redirect_message_for_protected_route(self):
        response = self.client.get(reverse('login'), {'next': reverse('notes.list')})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Please log in to continue.')
        self.assertContains(response, 'name="next"')
