"""
Ableton CMD - Entry Point

Launches the ableton-cmd server that bridges plugins with Ableton Live.
"""

import asyncio
import sys
import structlog

from src.ableton_cmd.server import AbletonCmdServer


def configure_logging():
    """Configure structured logging"""
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )


async def main_async():
    """Main async entry point"""
    from src.ableton_cmd.repl.console import REPLConsole

    logger = structlog.get_logger()

    # Print banner
    print("=" * 60)
    print("ableton-cmd v0.1.0")
    print("A direct, programmatic API server for Ableton Live")
    print("=" * 60)
    print()

    # Create server
    server = AbletonCmdServer()

    try:
        # Start the server
        await server.start()

        # Create REPL console
        repl = REPLConsole(server.ableton_client)

        # Run server and REPL concurrently
        await asyncio.gather(
            server.run(),
            repl.start(),
        )

    except KeyboardInterrupt:
        logger.info("Shutting down...")
        await server.stop()
    except Exception as e:
        logger.error("Server error", error=str(e), exc_info=True)
        await server.stop()
        sys.exit(1)


def main():
    """Main entry point"""
    configure_logging()

    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        print("\nShutdown complete")


if __name__ == "__main__":
    main()
