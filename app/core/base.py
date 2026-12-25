from django.conf import settings
from django.contrib.auth.models import User, Group
from django.db import transaction, IntegrityError
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError, PermissionDenied
import re


def require(condition, message="Invalid entry"):
    if not condition:
        raise ValidationError(message)


@api_view(["POST"])
@permission_classes([AllowAny])
@transaction.atomic
def register(request):
    d = request.data
    require(hasattr(d, "get"), "Object expected")
    role = d.get("role")
    require(
        isinstance(d.get("username"), str)
        and isinstance(d.get("password"), str)
        and role in settings.ROLES
        and re.fullmatch(r"[\w.@+-]{3,80}", d.get("username", ""))
        and 10 <= len(d.get("password", "")) <= 128,
        "Choose a valid username and a password of 10–128 characters",
    )
    try:
        with transaction.atomic():
            u = User.objects.create_user(d["username"], password=d["password"])
    except IntegrityError:
        raise ValidationError("Username taken")
    u.groups.add(Group.objects.get_or_create(name=role)[0])
    return Response({"created": True}, 201)


def dispatch(handler):
    @api_view(["GET", "POST"])
    def endpoint(request):
        u = request.user
        role = (
            "admin" if u.is_staff else u.groups.values_list("name", flat=True).first()
        )
        d = request.data
        require(hasattr(d, "get"), "Object expected")
        try:
            with transaction.atomic():
                out = handler(
                    u, role, d, d.get("action") if request.method == "POST" else None
                )
                if isinstance(out, dict):
                    return Response(dict(out, role=role, user=u.username))
                return out
        except (KeyError, ValueError, TypeError, IntegrityError, OverflowError):
            raise ValidationError("Check the values or refresh and retry")

    return endpoint
