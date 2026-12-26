import psutil
import json
import asyncio

from channels.generic.websocket import AsyncWebsocketConsumer


class SystemMonitorConsumer(AsyncWebsocketConsumer):

    async def connect(self):
        await self.accept()

        while True:
            cpu = await asyncio.to_thread(psutil.cpu_percent, 0.5)

            ram = psutil.virtual_memory()
            disk = psutil.disk_usage("/")

            data = {
                "cpu": cpu,
                "ram": {
                    "percent": ram.percent,
                    "used": round(ram.used / (1024 ** 3), 2),
                    "total": round(ram.total / (1024 ** 3), 2)
                },
                "disk": {
                    "percent": disk.percent,
                    "used": round(disk.used / (1024 ** 3), 2),
                    "total": round(disk.total / (1024 ** 3), 2)
                }
            }

            await self.send(text_data=json.dumps(data))
            await asyncio.sleep(1)