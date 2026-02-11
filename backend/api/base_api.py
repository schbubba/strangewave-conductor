import abc
import asyncio
from aiohttp import web
import aiohttp_cors
import ssl
import os
import logging
from logging.handlers import RotatingFileHandler


from backend.base_service import BaseService

class BaseApi(BaseService):

    def __init__(self, context):
        super().__init__(context)

        self.app = None
        self.runner = None
        self.service_types = []


    async def initialize(self):
        self.app = web.Application()

        self.services.append(self.context)

        for t in self.service_types:
            self.services.append(t(self.context, self.app))

        await self.setup_routes()

        await super().initialize()

        cors = aiohttp_cors.setup(self.app, defaults={
            "*": aiohttp_cors.ResourceOptions(
                allow_credentials=True,
                expose_headers=("Authorization",),
                allow_headers=("Content-Type", "Authorization"),
                allow_methods=("GET", "POST", "PUT", "DELETE", "OPTIONS"),
            )
        })
        for route in list(self.app.router.routes()):
            cors.add(route)

        self.runner = web.AppRunner(
            self.app,
            access_log=logging.getLogger("aiohttp.access"),
        )

        await self.runner.setup()
        ssl_context = None
        if self.context.enable_ssl:
            try:
                ssl_context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
                ssl_context.load_cert_chain(self.context.cert_path, self.context.key_path)
            except FileNotFoundError:
                self.logger.exception("Error: Certificate or key files not found.")
                exit()
            except ssl.SSLError as e:
                self.logger.exception(f"SSL error loading files: {e}")
                exit()
            self.site = web.TCPSite(self.runner, "0.0.0.0", self.context.api_port, ssl_context=ssl_context)
        else:
            print("NOT USING CERTS")
            self.site = web.TCPSite(self.runner, "0.0.0.0", self.context.api_port)


        await self.site.start()
        self.logger.info("API server started")

    async def shutdown(self):
        if self.site:
            await self.site.stop()
        if self.runner:
            await self.runner.cleanup()
        await self.context.shutdown()

        for service in self.services:
            await service.shutdown()
        self.logger.info("API server stopped")

        return await super().shutdown()

    @abc.abstractmethod
    async def setup_routes(self):
        pass
