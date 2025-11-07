# src/schemas/__init__.py
from __future__ import annotations

# Import submodules in an order that reduces forward-ref pain.
# (Add/remove modules here if you create more schema files.)
from importlib import import_module
import inspect
from pydantic import BaseModel
from .employee_experience import (
    EmergencyContactCreate,
    EmergencyContactUpdate,
    EmergencyContactRead,
    BankAccountCreate,
    BankAccountUpdate,
    BankAccountRead,
)
# Import modules (running package __init__ happens before any submodule import).
_modules = []
for name in (
    "src.schemas.base",
    "src.schemas.common",
    "src.schemas.job_title",
    "src.schemas.department",
    "src.schemas.employee",
    "src.schemas.job",
    "src.schemas.job_position",
    "src.schemas.leave",
    "src.schemas.leave_request",
    "src.schemas.pay_grade",
    "src.schemas.performance",
    "src.schemas.payroll",
    "src.schemas.document",
    "src.schemas.ai",
    "src.schemas.fastapi_user_schemas",
    "src.schemas.user",
):
    try:
        _modules.append(import_module(name))
    except Exception:
        # Don't block the whole app if one module has issues;
        # forward refs may still resolve after later imports.
        pass

# Rebuild all BaseModel subclasses we can see (a few passes help with interdeps).
def _rebuild_all() -> None:
    for _ in range(3):
        progressed = False
        for mod in list(_modules):
            for _, obj in inspect.getmembers(mod, inspect.isclass):
                if obj is BaseModel or not issubclass(obj, BaseModel):
                    continue
                if hasattr(obj, "model_rebuild"):
                    try:
                        ok = obj.model_rebuild()
                        progressed = progressed or bool(ok)
                    except Exception:
                        # Keep going; later passes often succeed.
                        pass
        if not progressed:
            break

_rebuild_all()

# Nothing to export explicitly; submodules expose their own symbols.
