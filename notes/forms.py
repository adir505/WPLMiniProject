from django import forms

from .models import Notes, Tag


class NotesForm(forms.ModelForm):
    tags = forms.CharField(
        required=False,
        help_text='Add comma-separated tags like django, linux, lab',
        widget=forms.TextInput(attrs={'class': 'form-control my-2', 'placeholder': 'django, linux, lab'}),
    )

    class Meta:
        model = Notes
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control my-5'}),
            'content': forms.Textarea(attrs={'class': 'form-control my-5'})
        }
        labels = {
            'title': 'Title',
            'content': 'Content'
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            self.fields['tags'].initial = ', '.join(self.instance.tags.values_list('name', flat=True))

    def clean_tags(self):
        raw_tags = self.cleaned_data.get('tags', '')
        unique_tags = []
        seen = set()

        for tag in raw_tags.split(','):
            normalized = tag.strip().lower()
            if normalized and normalized not in seen:
                seen.add(normalized)
                unique_tags.append(normalized)

        return unique_tags

    def save_tags(self, note):
        tag_names = self.cleaned_data.get('tags', [])
        tag_objects = [Tag.objects.get_or_create(name=name)[0] for name in tag_names]
        note.tags.set(tag_objects)
