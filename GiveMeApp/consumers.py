# import asyncio
# import jwt

# from channels.generic.websocket import AsyncJsonWebsocketConsumer
# from channels.db import database_sync_to_async
# from pages.models import Setting, User

# JWT_ALGORITHM = "HS256"


# @database_sync_to_async
# def authenticate_user(token):

#     if not token:
#         return None

#     setting = Setting.objects.filter(key="JWT_KEY").first()

#     if not setting or not setting.value:
#         return None

#     try:
#         payload = jwt.decode(
#             token,
#             setting.value,
#             algorithms=[JWT_ALGORITHM]
#         )

#         username = payload.get("username")

#         if not username:
#             return None

#         user = User.objects.filter(name=username).first()

#         if not user:
#             return None

#         return {
#             "name": user.name,
#             "permissions": user.permissions or []
#         }

#     except jwt.InvalidTokenError:
#         return None
    
# class ConsoleConsumer(AsyncJsonWebsocketConsumer):

#     async def connect(self):
#         self.user = None
#         self.process = None
#         await self.accept()

#     async def receive_json(self, content):

#         if content.get("type") == "auth":

#             self.user = await authenticate_user(
#                 content.get("token")
#             )

#             if not self.user:
#                 await self.close(code=4401)
#                 return

#             if "dashboard" not in self.user["permissions"]:
#                 await self.close(code=4403)
#                 return

#             await self.send_json({
#                 "type": "auth",
#                 "status": "success"
#             })

#             return

#         if not self.user:
#             await self.close(code=4401)
#             return

#         if content.get("type") == "command":
#             command = content.get("command", "").strip()

#             if command:
#                 await self.run_command(command)