import logging
import logging.config
import sys
import structlog
from structlog.types import Processor
from typing import List, Any, Dict, Optional
import uuid  # For correlation ID
import contextvars

# Context variable for correlation ID
correlation_id_var: contextvars.ContextVar[Optional[str]] = contextvars.ContextVar(
    "correlation_id", default=None
)


def add_correlation_id(
    logger: Any, method_name: str, event_dict: Dict[str, Any]
) -> Dict[str, Any]:
    """Add correlation_id to the log event dictionary if it exists."""
    correlation_id = correlation_id_var.get()
    if correlation_id:
        event_dict["correlation_id"] = correlation_id
    return event_dict


def configure_logging(log_level: str = "INFO") -> None:
    """
    Configures structured logging using structlog and integrates with standard logging.
    """
    timestamper = structlog.processors.TimeStamper(fmt="iso")

    shared_processors: List[Processor] = [
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        add_correlation_id,  # Add our custom correlation ID processor
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
    ]

    structlog.configure(
        processors=shared_processors
        + [
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configuration for standard logging, formatting for structlog
    # This setup ensures that standard loggers (used by libraries like uvicorn, sqlalchemy)
    # also output JSON if they go through the root handler.
    log_config = {
        "version": 1,
        "disable_existing_loggers": False,  # Keep existing loggers like uvicorn's
        "formatters": {
            "json_formatter": {
                "()": structlog.stdlib.ProcessorFormatter,
                "processor": structlog.processors.JSONRenderer(),
                "foreign_pre_chain": shared_processors,  # Apply shared processors to stdlib logs too
            },
            "colored_formatter": {  # For development console output
                "()": structlog.stdlib.ProcessorFormatter,
                "processor": structlog.dev.ConsoleRenderer(colors=True),
                "foreign_pre_chain": shared_processors,
            },
        },
        "handlers": {
            "console_json": {  # JSON to console
                "class": "logging.StreamHandler",
                "formatter": "json_formatter",
                "stream": sys.stdout,
            },
            "console_colored": {  # Colored to console (for dev)
                "class": "logging.StreamHandler",
                "formatter": "colored_formatter",
                "stream": sys.stdout,
            },
        },
        "root": {  # Root logger
            "handlers": ["console_json"],  # Default to JSON output
            "level": log_level.upper(),
        },
        # Configure uvicorn loggers to use our handlers if desired, or let them be.
        # For now, let uvicorn use its own default formatting for access logs,
        # but errors from uvicorn will propagate to root if not handled by uvicorn itself.
        "loggers": {
            "uvicorn": {
                "handlers": ["console_json"],  # Or ["console_colored"] for dev
                "level": "INFO",  # Uvicorn's own level
                "propagate": False,  # Don't pass to root if uvicorn handles it
            },
            "uvicorn.access": {
                "handlers": ["console_json"],  # Or keep uvicorn's default for access
                "level": "INFO",
                "propagate": False,
            },
            "uvicorn.error": {
                "handlers": ["console_json"],
                "level": "ERROR",  # Or "INFO" to capture more from uvicorn errors
                "propagate": False,
            },
            "sqlalchemy": {  # Example for SQLAlchemy logging
                "handlers": ["console_json"],
                "level": "WARNING",  # Or "INFO" for more verbosity, "DEBUG" for queries
                "propagate": False,
            },
            "alembic": {
                "handlers": ["console_json"],
                "level": "INFO",
                "propagate": False,
            },
        },
    }
    logging.config.dictConfig(log_config)

    # Example: Get a logger
    # log = structlog.get_logger(__name__)
    # log.info("Logging configured!", example_key="example_value")


# To make it configurable for development (colored) vs production (JSON)
# you might have a setting in your core.config like LOG_FORMAT = "json" or "console"
# and then choose the handler for root logger accordingly.
# For this exercise, we'll default to JSON.

# If running in an environment where you want colored logs (e.g. local dev):
# logging.getLogger("root").handlers = [logging.StreamHandler().setFormatter(log_config["formatters"]["colored_formatter"])]
# Or modify the "root" handlers in dictConfig directly based on an env var.
