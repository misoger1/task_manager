from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Task

User = get_user_model()


class TaskManagerTests(TestCase):
    def setUp(self):
        self.user1 = User.objects.create_user(username="user1", password="secret_password_1")
        self.user2 = User.objects.create_user(username="user2", password="secret_password_2")

    def test_redirect_anonymous_user_from_task_list(self):
        response = self.client.get(reverse("tasks:list"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_user_sees_only_own_tasks(self):
        own_task = Task.objects.create(owner=self.user1, title="Задача user1")
        Task.objects.create(owner=self.user2, title="Задача user2")

        self.client.force_login(self.user1)
        response = self.client.get(reverse("tasks:list"))
        self.assertContains(response, own_task.title)
        self.assertNotContains(response, "Задача user2")

    def test_pagination_five_tasks_per_page(self):
        for i in range(7):
            Task.objects.create(owner=self.user1, title=f"Задача {i}")

        self.client.force_login(self.user1)
        page1 = self.client.get(reverse("tasks:list"))
        self.assertEqual(len(page1.context["tasks"]), 5)

        page2 = self.client.get(reverse("tasks:list") + "?page=2")
        self.assertEqual(len(page2.context["tasks"]), 2)

    def test_create_task_valid_form(self):
        self.client.force_login(self.user1)
        response = self.client.post(
            reverse("tasks:create"),
            {
                "title": "Новая задача",
                "description": "Описание",
                "status": Task.Status.TODO,
            },
        )
        self.assertRedirects(response, reverse("tasks:list"))
        task = Task.objects.get(title="Новая задача")
        self.assertEqual(task.owner, self.user1)

    def test_create_task_invalid_form_rejected(self):
        self.client.force_login(self.user1)
        response = self.client.post(
            reverse("tasks:create"),
            {
                "title": "   ",
                "description": "",
                "status": Task.Status.TODO,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Task.objects.count(), 0)
        self.assertTrue(response.context["form"].errors)

    def test_cannot_edit_or_delete_other_users_task(self):
        foreign_task = Task.objects.create(owner=self.user2, title="Чужая задача")
        self.client.force_login(self.user1)

        edit_resp = self.client.post(
            reverse("tasks:update", kwargs={"pk": foreign_task.pk}),
            {
                "title": "Взлом",
                "description": "",
                "status": Task.Status.DONE,
            },
        )
        self.assertEqual(edit_resp.status_code, 404)

        delete_resp = self.client.post(
            reverse("tasks:delete", kwargs={"pk": foreign_task.pk})
        )
        self.assertEqual(delete_resp.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=foreign_task.pk).exists())