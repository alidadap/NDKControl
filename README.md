

# NDKControl

<p align="center">
  <strong>A Modular Django-Based Server Management Dashboard</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django">
  <img src="https://img.shields.io/badge/Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black" alt="Linux">
</p>

---

## 🚀 About

**NDKControl** is a modular, Django-based dashboard designed to simplify server management and administration.

It comes with two built-in applications, **Installer** and **GiveMeApp**, while allowing users to extend its functionality by installing additional applications — including apps they develop themselves.

## ✨ Features

- 🔐 **User Authentication:** Secure user login and access control.
- 🧩 **Modular Architecture:** Extend dashboard functionality through installable applications.
- 📦 **Installer:** Install and manage additional applications.
- 📥 **GiveMeApp:** Obtain additional applications for the dashboard.
- 🛠️ **Custom App Development:** Build your own applications and integrate them into NDKControl.
- 🔧 **Extensible System:** Add new tools without modifying the core system.
- 🐍 **Django Powered:** Built with Python and Django.

## 🔐 User Authentication

NDKControl includes an authentication system to manage dashboard access.

- User login and authentication.
- Session-based user management.
- Access control for protected dashboard pages.
- Permission-based access to applications and tools.

## 📦 Default Applications

### Installer

Responsible for installing and managing additional dashboard applications.

The Installer page also provides downloadable sample applications. You can download these examples, explore their structure, and use them as a starting point for developing your own applications.

### GiveMeApp

Provides a way to obtain additional apps and extend NDKControl's functionality.

## 📁 Applications Directory

The `apps/` directory contains ZIP packages of applications that can be installed through NDKControl.

### Available Applications

| Package | Description |
|---|---|
| `console.zip` | Terminal access |
| `loger.zip` | Log management |
| `editor.zip` | File editing |

### Directory Structure

```text
NDKControl/
├── apps/
│   ├── console.zip
│   ├── loger.zip
│   └── editor.zip
├── installer/
├── GiveMeApp/
├── pages/
├── NDKcontrol/
├── static/
├── media/
├── manage.py
└── requirements.txt
```

## 🛠️ Build Your Own Applications

**NDKControl allows you to create and install your own applications.**

You can develop custom tools using Python and Django, package them as ZIP files, and install them through the NDKControl Installer.

You can also download sample applications directly from the Installer page to learn how applications are structured and how to build your own.

This makes it possible to:

- Create applications tailored to your server management needs.
- Use downloadable sample apps as development templates.
- Add custom features and tools to your dashboard.
- Package your applications and install them whenever needed.
- Extend NDKControl without modifying its core code.

**Your dashboard, your applications, your rules.**

## 🧩 Installable Applications

Examples of applications that can extend NDKControl:

- Terminal Access
- File Management
- System Monitoring
- Server Administration
- Automation Tools

These are examples of installable extensions, not all built-in applications.

## 🏗️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend framework |
| Linux | Server environment |

## 🎯 Project Philosophy

**Keep the core lightweight. Install only what you need.**

NDKControl uses a modular architecture to keep the main dashboard simple while allowing users to customize its capabilities.

## 👨‍💻 Developer

**Ali (alidadap)**

GitHub: [@alidadap](https://github.com/alidadap)

---

<p align="center">
  <strong>NDKControl — Your Server, Your Tools, Your Control. 🚀</strong>
</p>

