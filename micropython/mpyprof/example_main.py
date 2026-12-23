import uasyncio as asyncio
from mpyprof.mpyprof import mpyProf
from mpyprof.log import Debug


###############################################################################
class AppEvent:
    Null = 0
    Timer1Hz = 1


###############################################################################
class AppContext:
    def __init__(self, *args, **kwargs):
        super().__init__()
        # Map positional arguments to default names in order
        defaults = "app"
        for name in defaults:
            setattr(self, name, None)

        for i, val in enumerate(args):
            if i < len(defaults):
                setattr(self, defaults[i], val)

        # Set or override with any keyword arguments
        for key, val in kwargs.items():
            setattr(self, key, val)


###############################################################################
class App(mpyProf):
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization on subsequent calls
            super().__init__()
            self._initialized = True
            self._started = False
            self._class_name = type(self).__name__
            # self._led = Pin(25,Pin.OUT)     # Onboard blue LED on Pro Micro nRF52840

    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)

    async def _timer_1hz(self):
        """generate timer event: 1Hz"""
        while True:
            await asyncio.sleep(1)  # wait for 1 second
            await self.post_event(AppEvent.Timer1Hz)

    # async def start(self, app_context):
    async def start(self, app_context, profiler=None):
        """app task"""
        if self._started:
            Debug.log(f"{self._class_name}: already started")
            return

        self._started = True
        self._profiler = profiler

        Debug.log(f"{self._class_name}: start() ...")
        self._app_context = app_context
        self._handlers = {
            AppEvent.Timer1Hz: self._handler_timer1hz,
        }

        self.timer_task = asyncio.create_task(self._timer_1hz())
        await super().message_loop_forever()

    async def _handler_timer1hz(self, msg):
        """Timer 1Hz handler"""
        Debug.log(f"{self._class_name}: handler_timer1hz")

        await self._app_context.gui.post_event(event=AppEvent.Timer1Hz)
        # self._led.value(not self._led.value())


###############################################################################
class Gui(mpyProf):
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):  # Prevent re-initialization on subsequent calls
            super().__init__()
            self._initialized = True
            self._started = False
            self._class_name = type(self).__name__

    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)

    async def start(self, app_context, profiler=None):
        """GUI task"""
        if self._started:
            Debug.log(f"{self._class_name}: already started")
            return

        self._started = True
        self._profiler = profiler

        Debug.log(f"{self._class_name}: start() ...")
        self._app_context = app_context
        self._handlers = {
            AppEvent.Timer1Hz: self._handler_timer1hz,
        }

        await super().message_loop_forever()

    async def _handler_timer1hz(self, msg):
        """Timer 1Hz handler"""
        Debug.log(f"{self._class_name}: handler_timer1hz")


###############################################################################
async def main():
    """main entry point for the application"""
    """ it creates the app context and starts the app and gui tasks """
    Debug.log(f"{__name__}: main() ...")

    app = App.get_instance()
    gui = Gui.get_instance()
    app_context = AppContext(app=app, gui=gui)
    asyncio.create_task(app.start(app_context))
    asyncio.create_task(gui.start(app_context))

    while True:
        await asyncio.sleep(1)


###############################################################################
try:
    asyncio.run(main())
except KeyboardInterrupt:
    Debug.log(f"{__name__}: main() exit")
