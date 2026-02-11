import abc
import asyncio
import os
import logging
from logging.handlers import RotatingFileHandler
from aiohttp import web
from backend.api.response_status import Status

from typing import TYPE_CHECKING

from backend.sse.sse_service import SSEService

if TYPE_CHECKING:
    from backend.api.api_context import ApiContext


class BaseService:
    _logging_configured = False

    def __init__(self, context):
        self._subclass_name = self._camel_to_snake(type(self).__name__)
        self.context: ApiContext = context
        self.tasks = []
        self.services = []
        self._logger: logging.Logger | None = None
        self.sse_service: SSEService = SSEService()

    # ----------------------------
    # Lifecycle / task management
    # ----------------------------

    def register_service(self, service):
        self.services.append(service)

    def add_task(self, task, name=None):
        self.tasks.append(asyncio.create_task(task, name=name))

    # ----------------------------
    # Logger access
    # ----------------------------

    @property
    def logger(self) -> logging.Logger:
        if not hasattr(self, '_logger') or self._logger is None:
            logger = logging.getLogger(self._subclass_name)
            logger.setLevel(logging.DEBUG)
            logger.propagate = True
            setattr(self, '_logger', logger)
        return self._logger

    # ----------------------------
    # Abstract lifecycle hooks
    # ----------------------------

    @abc.abstractmethod
    async def initialize(self):
        self.setup_logging()

        for service in self.services:
            await self._initialize(service)


    @abc.abstractmethod
    async def shutdown(self):
        for task in self.tasks:
            if self.context.enable_debug:
                print(task.get_name(), task.cancelled(), task.done())
            task.cancel()

        for service in self.services:
            await self._shutdown(service)

    async def _initialize(self, obj):
        await self._handle_lifecycle(obj, 'initialize')

    async def _shutdown(self, obj):
        await self._handle_lifecycle(obj, 'shutdown')

    async def _handle_lifecycle(self, obj, name: str):
        method = getattr(obj, name, None)
        if callable(method):
            await method()

    # ----------------------------
    # Logging setup (ROOT OWNS FILES)
    # ----------------------------

    def setup_logging(self):
        if BaseService._logging_configured:
            return

        os.makedirs(self.context.log_dir, exist_ok=True)

        root = logging.getLogger()
        root.setLevel(logging.INFO)
        root.handlers.clear()

        formatter = logging.Formatter(
            '[%(asctime)s] %(levelname)s %(name)s - %(message)s'
        )

        class ExactLevelFilter(logging.Filter):
            def __init__(self, level):
                self.level = level

            def filter(self, record: logging.LogRecord) -> bool:
                return record.levelno == self.level

        def add_handler(filename, level, level_filter=None):
            handler = RotatingFileHandler(
                os.path.join(self.context.log_dir, filename),
                maxBytes=10_000,
                backupCount=1,
            )
            handler.setLevel(level)
            handler.setFormatter(formatter)
            if level_filter:
                handler.addFilter(level_filter)
            root.addHandler(handler)

        # INFO only
        add_handler("info.log", logging.INFO, ExactLevelFilter(logging.INFO))

        # WARNING only
        add_handler("warning.log", logging.WARNING, ExactLevelFilter(logging.WARNING))

        # ERROR and above
        add_handler("error.log", logging.ERROR)

        # --- Force aiohttp into root ---
        for name in (
            "aiohttp.access",
            "aiohttp.server",
            "aiohttp.web",
            "aiohttp.client",
        ):
            logger = logging.getLogger(name)
            logger.handlers.clear()
            logger.propagate = True
            logger.setLevel(logging.INFO)

        BaseService._logging_configured = True

    # ----------------------------
    # Response helper
    # ----------------------------

    def _get_response(self, status: Status, message=None, data=None):
        result = {"status": status.name}
        if message:
            result["message"] = message
        if data:
            result["data"] = data

        return web.json_response(result, status=status.value)

    # ----------------------------
    # Utils
    # ----------------------------

    def _camel_to_snake(self, name: str) -> str:
        result = []
        for i, char in enumerate(name):
            if char.isupper() and i > 0:
                if i + 1 < len(name) and name[i + 1].islower():
                    result.append('_')
                elif not name[i - 1].isupper():
                    result.append('_')
            result.append(char.lower())
        return ''.join(result)
