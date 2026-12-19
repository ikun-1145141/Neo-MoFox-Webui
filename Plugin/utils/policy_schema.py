"""从核心策略构造函数反射生成策略参数 Schema。

参数名、类型和默认值来自 ``inspect.signature``；核心策略类里以
``raise ValueError`` 表达的数值约束无法从签名反射得到，因此对已知内置
策略在这里补充最小值和步长提示。
"""

from __future__ import annotations

import inspect
import types
from typing import Any, Union, get_args, get_origin

from src.kernel.llm.policy import create_policy_supported_types

from .config_types import PolicyParameterSchema, PolicySchema

# 核心策略构造函数的参数约束补充表：(策略名, 参数名) -> 约束。
_PARAMETER_CONSTRAINTS: dict[tuple[str, str], dict[str, Any]] = {
    ("load_balanced", "critical_penalty_multiplier"): {"minimum": 0, "step": 0.1},
    ("load_balanced", "default_penalty_increment"): {"minimum": 0, "step": 0.1},
    ("load_balanced", "latency_weight"): {"minimum": 0, "step": 1},
    ("load_balanced", "penalty_weight"): {"minimum": 0, "step": 1},
    ("load_balanced", "usage_penalty_weight"): {"minimum": 0, "step": 1},
}

_PREFERRED_ORDER = ("load_balanced", "round_robin", "weighted_round_robin")


def _unwrap_optional(annotation: Any) -> Any:
    """去掉 Optional / X | None 中的 None 类型。"""
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        args = [arg for arg in get_args(annotation) if arg is not type(None)]
        if len(args) == 1:
            return args[0]
    return annotation


def _annotation_kind(annotation: Any) -> str:
    """把构造函数类型注解映射为前端可渲染的参数类型。"""
    if annotation is inspect.Parameter.empty:
        return "string"

    annotation = _unwrap_optional(annotation)
    if annotation is bool:
        return "boolean"
    if annotation is int:
        return "integer"
    if annotation is float:
        return "number"
    if annotation is str:
        return "string"

    origin = get_origin(annotation)
    if origin is dict or annotation is dict:
        args = get_args(annotation)
        # weighted_round_robin 的 weights: dict[str, int] -> 按模型名填权重
        if len(args) == 2 and args[0] is str and args[1] is int:
            return "model_weights"
        return "json"
    if origin in (list, tuple) or annotation in (list, tuple):
        return "json"
    return "json"


def _json_safe_default(value: Any) -> Any:
    if value is inspect.Parameter.empty:
        return None
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, dict):
        return dict(value)
    return str(value)


def _build_parameter_schema(
    policy_name: str, parameter: inspect.Parameter
) -> PolicyParameterSchema:
    annotation = parameter.annotation
    kind = _annotation_kind(annotation)
    constraints = dict(_PARAMETER_CONSTRAINTS.get((policy_name, parameter.name), {}))
    if kind == "model_weights":
        constraints.setdefault("minimum", 1)
        constraints.setdefault("step", 1)
    elif kind == "integer":
        constraints.setdefault("step", 1)

    return PolicyParameterSchema(
        key=parameter.name,
        kind=kind,
        default=_json_safe_default(parameter.default),
        required=parameter.default is inspect.Parameter.empty,
        annotation=str(annotation) if annotation is not inspect.Parameter.empty else "",
        minimum=constraints.get("minimum"),
        step=constraints.get("step"),
    )


def _build_policy_schema(policy_name: str, policy_class: type) -> PolicySchema:
    try:
        signature = inspect.signature(policy_class.__init__, eval_str=True)
    except (TypeError, ValueError):
        signature = inspect.signature(policy_class.__init__)

    parameters: list[PolicyParameterSchema] = []
    for parameter in signature.parameters.values():
        if parameter.name == "self":
            continue
        if parameter.kind in (
            inspect.Parameter.VAR_POSITIONAL,
            inspect.Parameter.VAR_KEYWORD,
        ):
            continue
        parameters.append(_build_parameter_schema(policy_name, parameter))

    doc = inspect.getdoc(policy_class) or ""
    description = doc.splitlines()[0].strip() if doc else ""

    return PolicySchema(
        name=policy_name,
        description=description,
        parameters=parameters,
    )


def build_policy_schemas() -> list[PolicySchema]:
    """返回所有核心已注册策略的参数 Schema，内置策略按固定顺序排列。"""
    names = list(create_policy_supported_types.keys())
    ordered = [name for name in _PREFERRED_ORDER if name in names]
    ordered.extend(sorted(name for name in names if name not in ordered))
    return [
        _build_policy_schema(name, create_policy_supported_types[name])
        for name in ordered
    ]
