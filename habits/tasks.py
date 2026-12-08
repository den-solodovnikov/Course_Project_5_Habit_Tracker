from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services import send_telegram_message


@shared_task
def send_habit_reminder():
    """Проверяет привычки и отправляет напоминания в Telegram."""
    now = timezone.localtime(timezone.now())
    current_time = now.time().replace(second=0, microsecond=0)
    today = now.date()

    # Берем только полезные привычки (не приятные), у владельцев которых указан tg_chat_id
    habits = Habit.objects.filter(
        is_pleasant=False,
        owner__tg_chat_id__isnull=False,
    ).select_related("owner", "related_habit")

    for habit in habits:
        habit_time = habit.time.replace(second=0, microsecond=0)

        # Проверяем совпадение времени (часы и минуты)
        if habit_time == current_time:
            # Проверяем периодичность: либо еще ни разу не отправляли, либо прошло N дней
            if habit.last_reminder is None or (
                today - habit.last_reminder
            ) >= timedelta(days=habit.periodicity):
                message = (
                    f"Напоминание! Пора выполнить привычку: я буду {habit.action} "
                    f"в {habit.time.strftime('%H:%M')} в {habit.place}."
                )

                if habit.reward:
                    message += f"\nВознаграждение: {habit.reward}"
                elif habit.related_habit:
                    message += (
                        f"\nПриятная привычка после: {habit.related_habit.action}"
                    )

                send_telegram_message(habit.owner.tg_chat_id, message)

                # Обновляем дату последнего напоминания
                habit.last_reminder = today
                habit.save(update_fields=["last_reminder"])
