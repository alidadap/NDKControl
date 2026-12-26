from json import dumps, loads
import os
from pathlib import Path
import shutil
import zipfile

from django.http import HttpRequest, JsonResponse
from django.shortcuts import render, redirect

from NDKcontrol.settings import APPS_FILE, BASE_DIR, CUSTOM_APPS, TOOLS, reload_apps
from decorators import check_access
from installer.apps import InstallerConfig
from pages.models import Log, User

ICON = "⬇️"

def log(message):
    log = Log.objects.create(icon= ICON, app_name= "Application Manager", log= message)
    log.save()  

PKG_DIR = Path(BASE_DIR) / "static" / "packages"

def install(package:str, reinstall = False):
    
    app_name = package.split(".")[0]
    file_path = PKG_DIR / package
    
    if reinstall:

        # Remove old HTTP routes
        urls_file = BASE_DIR / "NDKcontrol" / "urls.py"

        with open(urls_file, "r") as file:
            lines = file.readlines()

        lines = [
            line for line in lines
            if line.replace(" ", "").strip()
            != f"path('{app_name}/',include('{app_name}.urls')),"
        ]

        with open(urls_file, "w") as file:
            file.writelines(lines)

        # Remove old WebSocket routes
        routing_file = BASE_DIR / "NDKcontrol" / "routing.py"

        if routing_file.exists():

            with open(routing_file, "r") as file:
                lines = file.readlines()

            lines = [
                line for line in lines
                if f"{app_name}_websocket_urlpatterns" not in line
            ]

            with open(routing_file, "w") as file:
                file.writelines(lines)

        # Remove old application
        shutil.rmtree(BASE_DIR / app_name, ignore_errors=True)

    zip_path = Path(file_path)
    extract_path = Path(Path(BASE_DIR) / "static" / f"WDI/{app_name}").resolve()
    extract_path.mkdir(parents=True, exist_ok=True)
    
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
            for member in zip_ref.infolist():
                target = (extract_path / member.filename).resolve()
    
                if not target.is_relative_to(extract_path):
                    raise ValueError("Invalid ZIP file path!")
            zip_ref.extractall(extract_path)
    app_files = os.listdir(extract_path)
    
    os.remove(file_path)
    
    if "apps.py" not in app_files:
        if app_name in app_files and "apps.py" in os.listdir(extract_path / app_name):
            tmp_path = Path(Path(BASE_DIR) / "static" / "WDI/tmp").resolve()
                    
            os.mkdir(tmp_path)
            shutil.move(extract_path / app_name, tmp_path)
            os.rmdir(extract_path)
            shutil.move(tmp_path / app_name, extract_path)
            os.rmdir(tmp_path)
        
        else:
            return "app structire is incorrect"
    
    with open(extract_path / "apps.py", "r") as file:
        lines = file.read().split("\n")
        for line in lines:
            chars = line.replace(" ", "")
            if "name=" in chars:
                app_name = chars.split("=")[1].replace("'", "").replace('"', '')
    
    
    
    shutil.copytree(extract_path, BASE_DIR / app_name)
    shutil.rmtree(extract_path)
    shutil.rmtree(PKG_DIR)
    
    if os.path.exists(BASE_DIR / app_name / "urls.py"):
        file_content = ""
        with open(BASE_DIR / "NDKcontrol" / "urls.py", "r") as file:
            lines = file.read().split("\n")
            main_index = 0
            for index, line in enumerate(lines):
                if line.replace(" ", "") == "urlpatterns=[":
                    main_index = index+1
            lines.insert(main_index, f"    path('{app_name}/', include('{app_name}.urls')),")
            
            for line in lines:
                file_content =  file_content + line + "\n"
                
        with open(BASE_DIR / "NDKcontrol" / "urls.py", "w") as file:
            file.write(file_content)
    log(f"app {app_name} successfuly installed!")

# Create your views here.

@check_access([InstallerConfig.name])
def index(req:HttpRequest):
    
    perm = req.session["auth_user"]["permissions"]
    username = req.session["auth_user"]["name"]
    tools = perm.copy()

    if "dashboard" in tools:
        tools.remove("dashboard")

    if "users" in tools:
        tools.remove("users")

    context = {
        "page": InstallerConfig.name,
        "apps": TOOLS,
        "name": username,
        "alpha": username[0],
        "perm": perm,
    }
    return render(req, 'installer/index.html', context=context)
    
    
    
    
def install_app(req:HttpRequest):
    global CUSTOM_APPS
        
    if req.method == "POST":
        uploaded_file = req.FILES.get("app_file")

        if not uploaded_file:
            return JsonResponse({
                "error": "No file uploaded"
            }, status=400)

        if not uploaded_file.name.lower().endswith(".zip"):
            return JsonResponse({
                "error": "Only ZIP files are allowed"
            }, status=400)
    
    PKG_DIR.mkdir(parents=True, exist_ok=True)
    file_path = PKG_DIR / uploaded_file.name
    app_name = uploaded_file.name.split(".")[0]
    
    with open(file_path, "wb") as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)
         
    if app_name in CUSTOM_APPS:
        install(uploaded_file.name, reinstall=True)
    else:
        CUSTOM_APPS.append(app_name)
        install(uploaded_file.name)
    
    reload_apps()
    
    with open(APPS_FILE, "w", encoding="utf-8") as file:
            file.write(dumps(CUSTOM_APPS))
            
    return redirect("/")



def uninstall_app(req:HttpRequest):
    global CUSTOM_APPS
    app_name = loads(req.body.decode()).get("appName")
    print(app_name)
    
    CUSTOM_APPS.pop(CUSTOM_APPS.index(app_name))
    
    users = User.objects.all()
    for user in users:
        if app_name in user.permissions:
            perm:list = user.permissions
            perm.remove(app_name)
            user.permissions = perm
            user.save()
            
    
    file_content = ""
    with open(BASE_DIR / "NDKcontrol" / "urls.py", "r") as file:
        lines = file.read().split("\n")
        for index, line in enumerate(lines):
            if line.replace(" ", "") == f"path('{app_name}/',include('{app_name}.urls')),":
                lines.pop(index)
        
        
        for line in lines:
            file_content =  file_content + line + "\n"
            
    with open(BASE_DIR / "NDKcontrol" / "urls.py", "w") as file:
        file.write(file_content)
    shutil.rmtree(BASE_DIR / app_name)
    
    reload_apps()
    with open(APPS_FILE, "w", encoding="utf-8") as file:
            file.write(dumps(CUSTOM_APPS))
    log(f"app {app_name} successfuly uninstalled!")
    
    return redirect('/')
    
    
    