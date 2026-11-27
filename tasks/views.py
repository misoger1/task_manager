from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import TaskForm
from .models import Task

VALID_STATUSES = {choice[0] for choice in Task.Status.choices}


class OwnerTaskQuerysetMixin:
    def get_queryset(self):
        return Task.objects.filter(owner=self.request.user)


class TaskListView(LoginRequiredMixin, OwnerTaskQuerysetMixin, ListView):
    model = Task
    template_name = "tasks/task_list.html"
    context_object_name = "tasks"
    paginate_by = 5

    def get_queryset(self):
        qs = super().get_queryset().order_by("-created_at", "-pk")
        status = self.request.GET.get("status", "")
        if status in VALID_STATUSES:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        status = self.request.GET.get("status", "")
        current_status = status if status in VALID_STATUSES else ""
        context["current_status"] = current_status
        context["status_choices"] = Task.Status.choices
        return context


class TaskDetailView(LoginRequiredMixin, OwnerTaskQuerysetMixin, DetailView):
    model = Task
    template_name = "tasks/task_detail.html"
    context_object_name = "task"


class TaskCreateView(LoginRequiredMixin, CreateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/task_form.html"
    success_url = reverse_lazy("tasks:list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Создание задачи"
        context["submit_label"] = "Создать"
        return context


class TaskUpdateView(LoginRequiredMixin, OwnerTaskQuerysetMixin, UpdateView):
    model = Task
    form_class = TaskForm
    template_name = "tasks/task_form.html"

    def get_success_url(self):
        return reverse("tasks:detail", kwargs={"pk": self.object.pk})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Редактирование задачи"
        context["submit_label"] = "Сохранить"
        return context


class TaskDeleteView(LoginRequiredMixin, OwnerTaskQuerysetMixin, DeleteView):
    model = Task
    template_name = "tasks/task_confirm_delete.html"
    context_object_name = "task"
    success_url = reverse_lazy("tasks:list")