
from functools import wraps
from typing import Callable

import jwt

from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect

from pages.models import Setting, User


JWT_ALGORITHM = "HS256"


def get_jwt_key():
    setting = Setting.objects.filter(key="JWT_KEY").first()
    return setting.value if setting else None


def get_token(req: HttpRequest):
    auth = req.headers.get("Authorization", "")

    if auth.startswith("Bearer "):
        return auth.split(" ", 1)[1]

    return req.COOKIES.get("token")


def login_required(view: Callable):

    @wraps(view)
    def wrapper(req: HttpRequest, *args, **kwargs):

        token = get_token(req)

        if not token:
            req.session["show_notif"] = True
            req.session["text_message"] = "Login required!"
            return redirect("/login")

        jwt_key = get_jwt_key()

        if not jwt_key:
            req.session["show_notif"] = True
            req.session["text_message"] = "JWT KEY ERROR!"
            return redirect("/login")

        try:
            payload = jwt.decode(
                token,
                jwt_key,
                algorithms=[JWT_ALGORITHM]
            )

            username = payload.get("username")

            if not username:
                raise jwt.InvalidTokenError()

            user = User.objects.filter(name=username).first()

            if not user:
                raise jwt.InvalidTokenError()

        except jwt.ExpiredSignatureError:
            req.session["show_notif"] = True
            req.session["text_message"] = "Session expired!"
            return redirect("/login")

        except jwt.InvalidTokenError:
            req.session["show_notif"] = True
            req.session["text_message"] = "Invalid token!"
            return redirect("/login")

        json_user = {
            "name":user.name,
            "permissions": user.permissions
        }
        req.session["auth_user"] = json_user

        return view(req, *args, **kwargs)

    return wrapper


def check_access(required_permissions: list[str]):

    def decorator(view: Callable):

        @wraps(view)
        @login_required
        def wrapper(req: HttpRequest, *args, **kwargs):

            user_permissions = req.session["auth_user"]["permissions"] or []

            if not all(
                permission in user_permissions
                for permission in required_permissions
            ):
                req.session["show_notif"] = True
                req.session["text_message"] = "Permission denied!"

                return redirect("/")

            return view(req, *args, **kwargs)

        return wrapper

    return decorator
