from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.views.generic.edit import DeleteView

from .forms import NotesForm
from .models import Notes, Tag


class NoteOwnerMixin(LoginRequiredMixin, UserPassesTestMixin):
    login_url = reverse_lazy('login')

    def get_queryset(self):
        return Notes.objects.filter(user=self.request.user)

    def test_func(self):
        note = self.get_object()
        return self.request.user == note.user


class NotesCreateView(LoginRequiredMixin, CreateView):
    model = Notes
    form_class = NotesForm
    template_name = 'notes_form.html'
    success_url = reverse_lazy('notes.list')
    login_url = reverse_lazy('login')

    def form_valid(self, form):
        form.instance.user = self.request.user
        response = super().form_valid(form)
        form.save_tags(self.object)
        return response


class NotesUpdateView(NoteOwnerMixin, UpdateView):
    model = Notes
    form_class = NotesForm
    template_name = 'notes_form.html'
    success_url = reverse_lazy('notes.list')

    def get_template_names(self):
        if self.request.headers.get('HX-Request') == 'true':
            return ['partials/note_inline_form.html']
        return [self.template_name]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['note'] = self.object
        return context

    def form_valid(self, form):
        response = super().form_valid(form)
        form.save_tags(self.object)
        if self.request.headers.get('HX-Request') == 'true':
            return render(self.request, 'partials/note_card.html', {'note': self.object})
        return response

    def form_invalid(self, form):
        if self.request.headers.get('HX-Request') == 'true':
            return self.render_to_response(self.get_context_data(form=form))
        return super().form_invalid(form)


class NotesDeleteView(NoteOwnerMixin, DeleteView):
    model = Notes
    template_name = 'notes_delete.html'
    context_object_name = 'note'
    success_url = reverse_lazy('notes.list')

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        success_url = self.get_success_url()
        self.object.delete()

        if request.headers.get('HX-Request') == 'true':
            return HttpResponse('')

        return HttpResponseRedirect(success_url)


class NotesListView(LoginRequiredMixin, ListView):
    model = Notes
    template_name = 'notes_list.html'
    context_object_name = 'notes'
    login_url = reverse_lazy('login')

    def get_queryset(self):
        queryset = self.request.user.notes.prefetch_related('tags').order_by('-created_at')
        query = self.request.GET.get('q', '').strip()
        tag = self.request.GET.get('tag', '').strip().lower()

        if query:
            queryset = queryset.filter(
                Q(title__icontains=query)
                | Q(content__icontains=query)
                | Q(tags__name__icontains=query)
            )

        if tag:
            queryset = queryset.filter(tags__name__iexact=tag)

        return queryset.distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_query'] = self.request.GET.get('q', '').strip()
        context['selected_tag'] = self.request.GET.get('tag', '').strip().lower()
        context['available_tags'] = Tag.objects.filter(notes__user=self.request.user).distinct()
        return context


class NotesDetailView(NoteOwnerMixin, DetailView):
    model = Notes
    template_name = 'notes_detail.html'
    context_object_name = 'note'

    def get_template_names(self):
        if self.request.headers.get('HX-Request') == 'true':
            return ['partials/note_card.html']
        return [self.template_name]
