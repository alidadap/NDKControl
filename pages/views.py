from json import loads
from math import log

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from jwt import encode

from NDKcontrol.settings import TOOLS
from decorators import check_access
from pages.apps import PagesConfig
from pages.models import Log, Setting, User

ICON = "👤"
# Create your views here.
def form_body_to_dict(body:bytes):
    dict_body = {}
    resived_body = body.decode().split('&')
    
    for item in resived_body:
        key,value = item.split('=')
        dict_body[key] = value
        
    return dict_body


def log_out(req:HttpRequest):
    res = redirect('/')
    res.delete_cookie("token")
    return res

def login(req:HttpRequest):
    
    if req.method == 'GET':
        context = {
            'show_notif': req.session.pop('show_notif', False),
            'show_dialog': req.session.pop('show_dialog', False),
            'alert_type': req.session.pop('alert_type', 'error'),
            'text_message': req.session.pop('text_message', '')
        }
        return render(req, 'auth/login.html', context)
    
    elif req.method == 'POST':
        body = form_body_to_dict(req.body)
        
        username = body.get('username')
        password = body.get('password')
        
        jwt_key = Setting.objects.filter(key = "JWT_KEY").first()
        jwt_key = jwt_key.value if jwt_key else None
        
        res = redirect('/')
        if jwt_key:
            password = encode({"password": password}, jwt_key, algorithm="HS256")
            user = User.objects.filter(name = username, password = password).first()
            if user:
                token = encode({"username":user.name, "permissions":user.permissions}, jwt_key, algorithm="HS256")
                res.set_cookie("token", token)
                
            else:
                req.session['show_notif'] = True
                req.session['text_message'] = 'User dose not exist or password is incorrect!'
                
                return redirect('/login')
            
        else:
            req.session['show_notif'] = True
            req.session['text_message'] = 'JWT KEY ERROR!'
            
            return redirect('/login')
        return res
        

    else:
        
        return HttpResponse('error')
    
       
def register(req:HttpRequest):
    
    if req.method == 'GET':
        context = {
            'show_notif': req.session.pop('show_notif', False),
            'show_dialog': req.session.pop('show_dialog', False),
            'alert_type': req.session.pop('alert_type', 'error'),
            'text_message': req.session.pop('text_message', '')
        }
        return render(req, 'auth/register.html', context)
        
    elif req.method == 'POST':
        body = form_body_to_dict(req.body)
        
        username = body.get('username')
        password = body.get('password')
        confrim_password = body.get('confrimPassword')
        
        print(username)
        print(password)
        print(confrim_password)
        
        res = redirect('/')
        if password == confrim_password:
            jwt_key = Setting.objects.filter(key = "JWT_KEY").first()
            jwt_key = jwt_key.value if jwt_key else None
            
            if jwt_key:
                encode({"password": password}, jwt_key, algorithm="HS256")
                user = User.objects.create(name= username,
                                           password= encode({"password": password}, jwt_key, algorithm="HS256"),
                                           permissions=["dashboard"])
                token = encode({"username":user.name, "permissions":user.permissions}, jwt_key, algorithm="HS256")
                res.set_cookie("token", token)
                
            else:
                req.session['show_notif'] = True
                req.session['text_message'] = 'JWT KEY ERROR!'
                
                return redirect('/register')
            
        else:
            req.session['show_notif'] = True
            req.session['text_message'] = 'Password does not match!'
            
            return redirect('/register')
        
        return res

    else:
        
        return HttpResponse('error')
        

@check_access(["dashboard"])
def dashboard(req: HttpRequest):
    perm = req.session["auth_user"]["permissions"]
    username = req.session["auth_user"]["name"]

    tools = perm.copy()

    if "dashboard" in tools:
        tools.remove("dashboard")

    if "users" in tools:
        tools.remove("users")
        
    logs = Log.objects.all().order_by('-id')
    print()
    context = {
        "page": "Dashboard",
        "logs": logs,
        "apps": TOOLS,
        "name": username,
        "alpha": username[0],
        "perm": perm,
        "tools_count": len(tools),
        "apps_count": len(TOOLS)
    }

    return render(req, "main/dashboard.html", context=context)


@check_access(["dashboard"])
def clear_logs(req:HttpRequest):
    Log.objects.all().delete()  
    return redirect('/')

@check_access(["users"])
def users(req:HttpRequest, cmd=''):
    if cmd == '':
        if req.method == 'GET':
            perm = req.session["auth_user"]["permissions"]
            username = req.session["auth_user"]["name"]
            users = User.objects.all()
            context = {
                "page":"User Managment",
                "apps":TOOLS,
                "name":username,
                "alpha":username[0],
                "perm": perm,
                "users": users
            }
            return render(req, 'main/users.html', context=context)
        elif req.method == 'POST':
            body = loads(req.body.decode())
            print(body)
            id = int(body.get('id'))
            
            password = body.get('password')
            passwd = False
            if password:
                confirm_password = body.get("confirm_password")
                if password == confirm_password:
                    jwt_key = Setting.objects.filter(key = "JWT_KEY").first()
                    jwt_key = jwt_key.value if jwt_key else None
                    if jwt_key:
                         passwd = encode({"password": password}, jwt_key, algorithm="HS256")
                    else:
                        req.session['show_notif'] = True
                        req.session['text_message'] = 'JWT KEY ERROR!'
                        
                        return redirect('/users')
                    
            user = User.objects.get(id=id)
            
            if passwd:
                user.password = passwd
                
            user.permissions = body.get('permissions')
            user.name = body.get('username')
            user.save()
            
            log = Log.objects.create(icon = ICON, app_name = "Aplication UserManager", log = f"user {user.name} successfuly saved")
            log.save()
            
            return HttpResponse("kir2")
            
        
        else:
            return HttpResponse("kir")
    else:
        path = cmd.split("=")
        main = path[0]
        
        match main:
            case "edit":
                perm = req.session["auth_user"]["permissions"]
                username = req.session["auth_user"]["name"]
                user = User.objects.get(id=int(path[1]))
                
                context = {
                            "page":"User Managment",
                            "apps":TOOLS,
                            "name":username,
                            "alpha":username[0],
                            "perm": perm,
                            "user": user
                        }
                return render(req, "main/users/permissions.html", context=context) 
            case "add":
                perm = req.session["auth_user"]["permissions"]
                username = req.session["auth_user"]["name"]
                user = User.objects.get(id=int(path[1]))
                
                context = {
                            "page":"User Managment",
                            "apps":TOOLS,
                            "name":username,
                            "alpha":username[0],
                            "perm": perm,
                            "user": user
                        }
                return render(req, "main/users/permissions.html", context=context) 