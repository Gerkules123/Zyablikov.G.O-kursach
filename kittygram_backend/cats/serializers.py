import base64
import datetime as dt
from django.utils import timezone

import webcolors
from django.core.files.base import ContentFile
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from .models import Achievement, AchievementCat, Cat, AdoptionRequest


class Hex2NameColor(serializers.Field):
    def to_representation(self, value):
        return value

    def to_internal_value(self, data):
        try:
            return webcolors.hex_to_name(data)
        except ValueError:
            raise serializers.ValidationError('Для этого цвета нет имени')


class AchievementSerializer(serializers.ModelSerializer):
    achievement_name = serializers.CharField(source='name')

    class Meta:
        model = Achievement
        fields = ('id', 'achievement_name')


class Base64ImageField(serializers.ImageField):
    def to_internal_value(self, data):
        if isinstance(data, str) and data.startswith('data:image'):
            try:
                format, imgstr = data.split(';base64,')
                ext = format.split('/')[-1]

                data = ContentFile(
                    base64.b64decode(imgstr),
                    name='temp.' + ext
                )

            except Exception:
                raise serializers.ValidationError(
                    'Некорректное изображение'
                )

        return super().to_internal_value(data)


class CatSerializer(serializers.ModelSerializer):
    # Подставляет текущего пользователя ДО валидаторов, поэтому owner не нужен в запросе
    owner = serializers.HiddenField(default=serializers.CurrentUserDefault())

    achievements = AchievementSerializer(required=False, many=True)
    color = Hex2NameColor()
    age = serializers.SerializerMethodField()
    image = Base64ImageField(required=False, allow_null=True)

    class Meta:
        model = Cat
        fields = ('id', 'name', 'color', 'birth_year', 'achievements', 'owner', 'age', 'image')
        validators = [
            UniqueTogetherValidator(
                queryset=Cat.objects.all(),
                fields=('name', 'owner'),
                message='У вас уже есть котик с таким именем'
            )
        ]

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        # HiddenField не возвращается, добавляем owner в ответ вручную:
        rep['owner'] = instance.owner_id
        return rep

    def get_age(self, obj):
        return timezone.now().year - obj.birth_year

    def create(self, validated_data):
        achievements = validated_data.pop('achievements', [])
        cat = Cat.objects.create(**validated_data)
        for achievement in achievements:
            current_achievement, _ = Achievement.objects.get_or_create(**achievement)
            AchievementCat.objects.create(achievement=current_achievement, cat=cat)
        return cat

    def update(self, instance, validated_data):
        achievements_data = validated_data.pop('achievements', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if achievements_data is not None:
            lst = []
            for achievement in achievements_data:
                current_achievement, _ = Achievement.objects.get_or_create(**achievement)
                lst.append(current_achievement)
            instance.achievements.set(lst)

        instance.save()
        return instance


class AdoptionRequestSerializer(serializers.ModelSerializer):
    cat_owner_id = serializers.ReadOnlyField(source='cat.owner.id')
    applicant_name = serializers.ReadOnlyField(source='applicant.username')
    applicant_email = serializers.ReadOnlyField(source='applicant.email')
    cat_name = serializers.ReadOnlyField(source='cat.name')
    cat_owner = serializers.ReadOnlyField(source='cat.owner.username')

    class Meta:
        model = AdoptionRequest
        fields = [
            'id', 'cat', 'cat_name',
            'applicant', 'applicant_name', 'applicant_email',
            'status', 'message', 'admin_comment',
            'created_at', 'updated_at',
            'cat_owner', 'cat_owner_id'   # <-- добавили
        ]
        read_only_fields = ['applicant', 'created_at', 'updated_at']


class AdoptionRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdoptionRequest
        fields = ['cat', 'message']

    def validate_cat(self, value):
        if value.is_adopted:
            raise serializers.ValidationError('Этот кот уже усыновлён')
        if value.owner == self.context['request'].user:
            raise serializers.ValidationError('Нельзя подать заявку на усыновление своего кота')
        return value

    def validate(self, data):
        user = self.context['request'].user
        cat = data['cat']
        if AdoptionRequest.objects.filter(applicant=user, cat=cat).exists():
            raise serializers.ValidationError('У вас уже есть активная заявка на этого кота')
        return data


class AdoptionRequestStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = AdoptionRequest
        fields = ['status', 'admin_comment']

    def validate_status(self, value):
        if value not in ['approved', 'rejected']:
            raise serializers.ValidationError('Статус может быть только "approved" или "rejected"')
        return value