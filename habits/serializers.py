from rest_framework import serializers
from habits.models import Habit
from habits.validators import (
    RewardOrRelatedValidator,
    DurationValidator,
    RelatedHabitIsPleasantValidator,
    PleasantHabitValidator,
    PeriodicityValidator,
)


class HabitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Habit
        fields = "__all__"
        read_only_fields = (
            "id",
            "owner",
        )
        validators = [
            RewardOrRelatedValidator("related_habit", "reward"),
            DurationValidator("duration"),
            RelatedHabitIsPleasantValidator("related_habit"),
            PleasantHabitValidator(),
            PeriodicityValidator("periodicity"),
        ]
