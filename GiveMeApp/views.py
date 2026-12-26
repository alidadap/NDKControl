
import io
import json
import zipfile

from pathlib import Path

from django.http import HttpRequest, FileResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from NDKcontrol.settings import BASE_DIR, TOOLS
from .apps import AppConfig
from .decorators import check_access


def zip_folder(folder_path, output_buffer):

    folder = Path(folder_path).resolve()

    excluded = {
        "__pycache__",
        ".git",
        ".venv",
        "venv",
        "node_modules",
    }

    with zipfile.ZipFile(
        output_buffer,
        "w",
        compression=zipfile.ZIP_DEFLATED,
        compresslevel=6,
    ) as archive:

        for file in folder.rglob("*"):

            if not file.is_file():
                continue

            relative_path = file.relative_to(folder)

            # Exclude unnecessary directories
            if any(part in excluded for part in relative_path.parts):
                continue

            # Exclude environment files
            if file.name in {
                ".env",
                ".env.local",
                ".env.production",
            }:
                continue

            # Prevent external symbolic links
            resolved_file = file.resolve()

            try:
                resolved_file.relative_to(folder)
            except ValueError:
                continue

            archive_name = Path(folder.name) / relative_path

            archive.write(
                resolved_file,
                archive_name.as_posix()
            )


@check_access([AppConfig.name])
def index(req: HttpRequest):

    perm = req.session["auth_user"]["permissions"]
    username = req.session["auth_user"]["name"]

    tools = perm.copy()

    if "dashboard" in tools:
        tools.remove("dashboard")

    if "users" in tools:
        tools.remove("users")

    context = {
        "page": AppConfig.name,
        "apps": TOOLS,
        "name": username,
        "alpha": username[0],
        "perm": perm,
    }

    return render(
        req,
        f"{AppConfig.name}/index.html",
        context=context
    )


@check_access([AppConfig.name])
@require_POST
def download(req: HttpRequest):

    try:
        body = json.loads(req.body.decode("utf-8"))
        app_name = body.get("selectApp")

        if not isinstance(app_name, str) or not app_name:
            return JsonResponse({
                "error": "Invalid application name"
            }, status=400)

        # Only allow applications listed in TOOLS
        if app_name not in TOOLS:
            return JsonResponse({
                "error": "Application not found"
            }, status=404)

        base_dir = Path(BASE_DIR).resolve()

        app_path = (base_dir / app_name).resolve()

        # Security: prevent directory traversal
        try:
            app_path.relative_to(base_dir)
        except ValueError:
            return JsonResponse({
                "error": "Invalid application path"
            }, status=403)

        if not app_path.is_dir():
            return JsonResponse({
                "error": "Application directory not found"
            }, status=404)

        # Generate ZIP in memory
        output_buffer = io.BytesIO()

        zip_folder(
            app_path,
            output_buffer
        )

        output_buffer.seek(0)

        filename = f"{app_path.name}.zip"

        return FileResponse(
            output_buffer,
            as_attachment=True,
            filename=filename,
            content_type="application/zip"
        )

    except json.JSONDecodeError:
        return JsonResponse({
            "error": "Invalid JSON request"
        }, status=400)

    except Exception as error:
        print(f"App Downloader Error: {error}")

        return JsonResponse({
            "error": "Could not create ZIP file"
        }, status=500)
