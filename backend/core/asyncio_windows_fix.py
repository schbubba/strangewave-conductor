"""
Cross-platform asyncio error suppression.

This suppresses harmless Windows connection reset errors that occur when
clients disconnect during video streaming. On other platforms, it does nothing.

This is safe to use in cross-platform applications.
"""

import logging
import sys


def suppress_asyncio_connection_errors():
    """
    Suppress harmless ConnectionResetError from asyncio on Windows.
    
    On Windows, asyncio's ProactorEventLoop raises errors when trying to 
    clean up connections that clients have already closed. This is harmless
    and expected during video streaming (pause, seek, etc.).
    
    On Linux/macOS, this function does nothing - the error doesn't occur there.
    
    Call this once during application startup, before running your aiohttp app.
    """
    
    if sys.platform != 'win32':
        # Not Windows - this issue doesn't occur on Unix-like systems
        return
    
    class AsyncioConnectionResetFilter(logging.Filter):
        """Filter to suppress Windows asyncio connection cleanup errors."""
        
        def filter(self, record):
            # Only filter asyncio ERROR-level logs
            if record.name != 'asyncio' or record.levelno != logging.ERROR:
                return True
            
            # Filter out _call_connection_lost errors
            if '_call_connection_lost' in record.getMessage():
                return False
            
            # Filter out ConnectionResetError exceptions
            if record.exc_info and record.exc_info[0] is ConnectionResetError:
                return False
            
            return True
    
    # Apply filter to asyncio logger
    logging.getLogger('asyncio').addFilter(AsyncioConnectionResetFilter())
    print("Applied Windows asyncio error suppression")


# Simple usage example:
if __name__ == '__main__':
    from aiohttp import web
    
    # Just call this once at startup
    suppress_asyncio_connection_errors()
    
    # Then set up your app normally
    app = web.Application()
    # ... add your routes ...
    
    web.run_app(app, host='0.0.0.0', port=8080)