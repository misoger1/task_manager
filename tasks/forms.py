from django import forms
from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "status"]
        labels = {
            "title": "Название задачи",
            "description": "Описание",
            "status": "Статус",
        }

    def clean_title(self):
        title = (self.cleaned_data.get("title") or "").strip()
        if not title:
            raise forms.ValidationError("Название задачи не может быть пустым.")
        if len(title) > 150:
            raise forms.ValidationError("Название задачи не должно превышать 150 символов.")
        return title