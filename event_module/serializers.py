from rest_framework import serializers
from .models import User, Event, EventRegistration
from django.contrib.auth import authenticate

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    image = serializers.ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ('id', 'email', 'full_name', 'password', 'image')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)



class EventMiniSerializer(serializers.ModelSerializer):
    available_slots = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = (
            'id',
            'title',
            'date',
            'location',
            'image',
            'description',
            'capacity',
            'active',
            'available_slots',
        )

    def get_available_slots(self, obj):
        return obj.capacity - obj.registrations.count()


class EventRegistrationSerializer(serializers.ModelSerializer):
    event = EventMiniSerializer(read_only=True)

    class Meta:
        model = EventRegistration
        fields = (
            'id',
            'event',
            'registered_at',
        )





# class EventSerializer(serializers.ModelSerializer):
#     available_slots = serializers.SerializerMethodField()
#
#     class Meta:
#         model = Event
#         fields = '__all__'
#         read_only_fields = ('created_by',)
#
#     def get_available_slots(self, obj):
#         return obj.capacity - obj.registrations.count()



class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'full_name',
            'role',
            'image',
            'created_at',
        )
        read_only_fields = ('email', 'role', 'created_at')


