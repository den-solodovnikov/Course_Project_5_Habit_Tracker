from rest_framework.serializers import ValidationError


class RewardOrRelatedValidator:
    """Исключает одновременный выбор связанной привычки и указания вознаграждения."""

    def __init__(self, field1, field2):
        self.field1 = field1
        self.field2 = field2

    def __call__(self, value):
        related = dict(value).get(self.field1)
        reward = dict(value).get(self.field2)
        if related and reward:
            raise ValidationError(
                "Нельзя одновременно выбрать связанную привычку и указать вознаграждение."
            )


class DurationValidator:
    """Время выполнения должно быть не больше 120 секунд."""

    def __init__(self, field):
        self.field = field

    def __call__(self, value):
        duration = value.get(self.field)
        if duration is not None and duration > 120:
            raise ValidationError("Время на выполнение не должно превышать 120 секунд")


class RelatedHabitIsPleasantValidator:
    """В связанные привычки могут попадать только привычки с признаком приятной привычки."""

    def __init__(self, field):
        self.field = field

    def __call__(self, value):
        related = value.get(self.field)
        if related is not None and not related.is_pleasant:
            raise ValidationError(
                "В связанные привычки можно добавлять только привычки с признаком приятной привычки."
            )


class PleasantHabitValidator:
    """У приятной привычки не может быть вознаграждения или связанной привычки."""

    def __call__(self, value):
        data = dict(value)
        if data.get("is_pleasant"):
            if data.get("reward") or data.get("related_habit"):
                raise ValidationError(
                    "У приятной привычки не может быть вознаграждения или связанной привычки."
                )


class PeriodicityValidator:
    """Нельзя выполнять привычку реже, чем 1 раз в 7 дней."""

    def __init__(self, field):
        self.field = field

    def __call__(self, value):
        periodicity = value.get(self.field)
        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise ValidationError(
                "Периодичность выполнения должна быть от 1 до 7 дней."
            )
