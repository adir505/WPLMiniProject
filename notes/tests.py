from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Notes


class NotesViewTests(TestCase):
    def setUp(self):
        self.password = 'StrongPass123'
        self.owner = User.objects.create_user(username='owner', password=self.password)
        self.other_user = User.objects.create_user(username='other', password=self.password)
        self.note = Notes.objects.create(
            title='Owner note',
            content='Private content',
            user=self.owner,
        )

    def test_anonymous_user_is_redirected_from_notes_list(self):
        response = self.client.get(reverse('notes.list'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('notes.list')}")

    def test_create_view_renders_form_fields_for_logged_in_user(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.new'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="title"')
        self.assertContains(response, 'name="content"')
        self.assertContains(response, 'name="tags"')

    def test_logged_in_user_can_create_note(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.post(
            reverse('notes.new'),
            {'title': 'Created note', 'content': 'Created content', 'tags': 'django, linux'},
        )

        self.assertRedirects(response, reverse('notes.list'))
        created_note = Notes.objects.get(title='Created note', user=self.owner)
        self.assertEqual(set(created_note.tags.values_list('name', flat=True)), {'django', 'linux'})

    def test_detail_view_renders_for_note_owner(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.detail', kwargs={'pk': self.note.pk}))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.note.title)

    def test_detail_view_renders_markdown_content(self):
        self.note.content = '**Bold** text with `code`'
        self.note.save()
        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.detail', kwargs={'pk': self.note.pk}))

        self.assertContains(response, '<strong>Bold</strong>', html=True)
        self.assertContains(response, '<code>code</code>', html=True)

    def test_detail_view_escapes_raw_html_in_markdown_content(self):
        self.note.content = '<script>alert("x")</script> **safe**'
        self.note.save()
        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.detail', kwargs={'pk': self.note.pk}))

        self.assertNotContains(response, '<script>alert("x")</script>', html=True)
        self.assertContains(response, '<strong>safe</strong>', html=True)

    def test_list_view_shows_clean_markdown_preview(self):
        self.note.content = '# Django Lab Notes\n\n**Important:** finish Phase 2 with `python manage.py runserver`'
        self.note.save()
        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.list'))

        self.assertContains(response, 'Django Lab Notes')
        self.assertContains(response, 'Important: finish Phase 2')
        self.assertNotContains(response, '**Important:**')
        self.assertNotContains(response, '`python manage.py runserver`')

    def test_search_filters_notes_by_title_content_and_tag(self):
        tagged_note = Notes.objects.create(
            title='Celery setup',
            content='Configure Redis broker for async jobs',
            user=self.owner,
        )
        tagged_note.tags.create(name='async')

        other_note = Notes.objects.create(
            title='Arch Linux fixes',
            content='Pacman mirrorlist cleanup',
            user=self.owner,
        )

        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.list'), {'q': 'redis'})
        self.assertContains(response, 'Celery setup')
        self.assertNotContains(response, 'Arch Linux fixes')

        response = self.client.get(reverse('notes.list'), {'q': 'async'})
        self.assertContains(response, 'Celery setup')
        self.assertNotContains(response, 'Arch Linux fixes')

    def test_tag_filter_shows_only_matching_notes(self):
        python_note = Notes.objects.create(title='Python note', content='Django ORM tips', user=self.owner)
        linux_note = Notes.objects.create(title='Linux note', content='System maintenance', user=self.owner)
        python_note.tags.create(name='python')
        linux_note.tags.create(name='linux')

        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.list'), {'tag': 'python'})

        self.assertContains(response, 'Python note')
        self.assertNotContains(response, 'Linux note')

    def test_search_only_returns_logged_in_users_notes(self):
        Notes.objects.create(
            title='Private other note',
            content='redis secrets',
            user=self.other_user,
        )

        self.client.login(username='owner', password=self.password)

        response = self.client.get(reverse('notes.list'), {'q': 'redis'})

        self.assertNotContains(response, 'Private other note')

    def test_owner_can_update_note(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.post(
            reverse('notes.update', kwargs={'pk': self.note.pk}),
            {'title': 'Updated title', 'content': 'Updated content', 'tags': 'python, backend'},
        )

        self.assertRedirects(response, reverse('notes.list'))
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Updated title')
        self.assertEqual(set(self.note.tags.values_list('name', flat=True)), {'python', 'backend'})

    def test_htmx_edit_request_returns_inline_form_partial(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.get(
            reverse('notes.update', kwargs={'pk': self.note.pk}),
            HTTP_HX_REQUEST='true',
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Save changes')
        self.assertContains(response, 'hx-post=')
        self.assertNotContains(response, '<!doctype html>')

    def test_htmx_edit_post_returns_updated_note_card(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.post(
            reverse('notes.update', kwargs={'pk': self.note.pk}),
            {
                'title': 'Inline edited note',
                'content': '**Fresh** inline content',
                'tags': 'htmx, ui',
            },
            HTTP_HX_REQUEST='true',
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Inline edited note')
        self.assertContains(response, '#htmx')
        self.assertContains(response, 'Quick edit')
        self.assertNotContains(response, 'name="title"')

    def test_other_users_cannot_view_another_users_note(self):
        self.client.login(username='other', password=self.password)

        response = self.client.get(reverse('notes.detail', kwargs={'pk': self.note.pk}))

        self.assertEqual(response.status_code, 404)

    def test_other_users_cannot_edit_another_users_note(self):
        self.client.login(username='other', password=self.password)

        response = self.client.get(reverse('notes.update', kwargs={'pk': self.note.pk}))

        self.assertEqual(response.status_code, 404)

    def test_owner_can_delete_note(self):
        self.client.login(username='owner', password=self.password)

        response = self.client.post(reverse('notes.delete', kwargs={'pk': self.note.pk}))

        self.assertRedirects(response, reverse('notes.list'))
        self.assertFalse(Notes.objects.filter(pk=self.note.pk).exists())
