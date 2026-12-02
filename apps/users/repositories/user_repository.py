from django.contrib.auth.models import Group

from apps.users.models import User


class UserRepository:

    @staticmethod
    def create_user(**data):
        return User.objects.create_user(**data)

    @staticmethod
    def get_group(name):
        return Group.objects.get(name=name)

    @staticmethod
    def add_to_group(user, group):
        user.groups.add(group)

    @staticmethod
    def is_in_group(user, name):
        return user.groups.filter(name=name).exists()
