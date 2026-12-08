from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from habits.models import Habit
from users.models import User


class HabitTestCase(APITestCase):
    client: APIClient

    def setUp(self):
        # Создаем двух пользователей для проверки прав доступа
        self.user = User.objects.create(email="owner@test.com")
        self.user.set_password("pass123456")
        self.user.save()

        self.other_user = User.objects.create(email="other@test.com")
        self.other_user.set_password("pass123456")
        self.other_user.save()

        # Авторизуем первого пользователя
        self.client.force_authenticate(user=self.user)

        # Создаем полезную привычку первого пользователя
        self.habit = Habit.objects.create(
            owner=self.user,
            place="Парк",
            time="08:00:00",
            action="Бегать 15 минут",
            is_pleasant=False,
            periodicity=1,
            reward="Вкусный кофе",
            duration=120,
            is_public=True,
        )

    def test_habit_list(self):
        """Тест вывода списка привычек текущего пользователя."""
        url = reverse("habits:habit_list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_public_habit_list(self):
        """Тест вывода публичных привычек для другого пользователя."""
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:habit_list_public")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_habit_create(self):
        """Тест успешного создания привычки."""
        url = reverse("habits:habit_create")
        data = {
            "place": "Дом",
            "time": "21:00:00",
            "action": "Читать книгу",
            "periodicity": 2,
            "reward": "Чашка чая",
            "duration": 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Habit.objects.count(), 2)

    def test_habit_update_by_owner(self):
        """Тест редактирования привычки владельцем."""
        url = reverse("habits:habit_update", args=[self.habit.pk])
        response = self.client.patch(url, {"place": "Стадион"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.place, "Стадион")

    def test_habit_update_by_other_user_forbidden(self):
        """Тест запрета на редактирование чужой привычки."""
        self.client.force_authenticate(user=self.other_user)
        url = reverse("habits:habit_update", args=[self.habit.pk])
        response = self.client.patch(url, {"place": "Чужое место"})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_habit_delete(self):
        """Тест удаления привычки владельцем."""
        url = reverse("habits:habit_delete", args=[self.habit.pk])
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 0)

    def test_validation_duration_exceeded(self):
        """Валидатор: время выполнения не больше 120 секунд."""
        url = reverse("habits:habit_create")
        data = {
            "place": "Дом",
            "time": "10:00:00",
            "action": "Тренировка",
            "duration": 150,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_reward_and_related_together(self):
        """Валидатор: нельзя указать одновременно вознаграждение и связанную привычку."""
        pleasant = Habit.objects.create(
            owner=self.user,
            place="Ванная",
            time="22:00:00",
            action="Принять ванну",
            is_pleasant=True,
            duration=60,
        )
        url = reverse("habits:habit_create")
        data = {
            "place": "Улица",
            "time": "19:00:00",
            "action": "Прогулка",
            "reward": "Шоколадка",
            "related_habit": pleasant.pk,
            "duration": 60,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_related_must_be_pleasant(self):
        """Валидатор: связанной может быть только приятная привычка."""
        url = reverse("habits:habit_create")
        data = {
            "place": "Офис",
            "time": "12:00:00",
            "action": "Выпить воды",
            "related_habit": self.habit.pk,
            "duration": 30,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_pleasant_cannot_have_reward(self):
        """Валидатор: у приятной привычки не может быть вознаграждения."""
        url = reverse("habits:habit_create")
        data = {
            "place": "Диван",
            "time": "20:00:00",
            "action": "Посмотреть сериал",
            "is_pleasant": True,
            "reward": "Пицца",
            "duration": 120,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_validation_periodicity_more_than_7_days(self):
        """Валидатор: периодичность не реже 1 раза в 7 дней."""
        url = reverse("habits:habit_create")
        data = {
            "place": "Дом",
            "time": "15:00:00",
            "action": "Уборка",
            "periodicity": 8,
            "duration": 100,
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
