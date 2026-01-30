from rest_framework import serializers
from .models import *

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'password', 'email', 'role')

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        if user.role == 'company':
            Company.objects.create(user=user, name=user.username)
        else:
            Candidate.objects.create(user=user)
        return user

class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'

class JobSerializer(serializers.ModelSerializer):
    company_name = serializers.ReadOnlyField(source='company.name')

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ('company',)

class ApplicationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.ReadOnlyField(source='candidate.user.username')
    job_title = serializers.ReadOnlyField(source='job.title')

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ('candidate', 'job')
