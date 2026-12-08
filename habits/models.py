from django.db import models

from config import settings

NULLABLE = {"blank": True, "null": True}


class Habit(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Создатель привычки",
        **NULLABLE,
    )
    place = models.CharField(
        max_length=255,
        verbose_name="Место выполнения привычки",
        help_text="Укажите место выполнения привычки",
    )
    time = models.TimeField(
        verbose_name="Время выполнения привычки",
        help_text="Укажите время для выполнения привычки",
    )
    action = models.TextField(
        verbose_name="Действие",
        help_text="Укажите действие, которое представляет собой привычка",
    )
    is_pleasant = models.BooleanField(
        default=False,
        verbose_name="Признак приятоной",
        help_text="Это приятная привычка (ДА/НЕТ)",
    )
    related_habit = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        verbose_name="Связанная привычка",
        help_text="Выберите связанную привычку",
        **NULLABLE,
    )
    periodicity = models.PositiveSmallIntegerField(
        default=1,
        verbose_name="Периодичность (в днях)",
        help_text="Укажите периодичность выполнения привычки",
    )
    reward = models.CharField(
        max_length=255,
        verbose_name="Вознаграждение",
        help_text="Чем себя вознаградить после выполнения?",
    )
    duration = models.PositiveSmallIntegerField(
        verbose_name="Продолжительность",
        help_text="Время на выполнение привычки",
    )
    is_public = models.BooleanField(
        default=False,
        verbose_name="Признак публичности",
        help_text="Открыт общий доступ к привычке?",
    )
    last_reminder = models.DateField(
        blank=True,
        null=True,
        verbose_name="Дата последнего напоминания",
    )

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-id"]

    def __str__(self):
        return f"Я буду {self.action} в {self.time} в {self.place}"
