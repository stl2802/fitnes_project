from django.contrib.auth.decorators import user_passes_test

from .models import User


def trainer_required(function=None, redirect_url='profile'):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.role == User.Role.TRAINER,
        login_url=redirect_url,
    )
    if function:
        return actual_decorator(function)
    return actual_decorator


def client_required(function=None, redirect_url='profile'):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.role == User.Role.CLIENT,
        login_url=redirect_url,
    )
    if function:
        return actual_decorator(function)
    return actual_decorator
