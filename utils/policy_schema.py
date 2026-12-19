"""从核心策略的 Pydantic 参数模型生成策略参数 Schema。

本模块是 WebUI 调度策略参数表单的唯一 Schema 来源：

- 参数名、类型、默认值和约束（``ge`` / ``gt`` / ``step`` 等）均来自策略类
  声明的 ``params_model``（``PolicyParams`` 子类）的 ``model_fields``；
- 通过 ``POLICY_SPECS`` 枚举核心已注册策略，输出顺序稳定；
- 不反射策略构造函数签名，也不再维护参数约束补充表。

生成的 :class:`PolicySchema` 列表由 ``ModelConfigManager.list_policy_schemas``
提供给 ``GET /webui/api/config-model/policies``。
"""

from __future__ import annotations

import inspect
import types
from typing import Annotated, Any, Union, get_args, get_origin

from pydantic_core import PydanticUndefined

from src.kernel.llm.policy import POLICY_SPECS, PolicySpec

from .config_types import PolicyParameterSchema, PolicySchema

def _unwrap_optional(annotation: Any) -> Any:
    """去掉 Optional / X | None 中的 None 类型。"""
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        args = [arg for arg in get_args(annotation) if arg is not type(None)]
        if len(args) == 1:
            return args[0]
    return annotation


def _unwrap_annotated(annotation: Any) -> Any:
    """递归解包 Annotated[X, ...] 得到基础类型 X。"""
    while get_origin(annotation) is Annotated:
        annotation = get_args(annotation)[0]
    return annotation


def _annotation_kind(annotation: Any) -> str:
    """把参数模型字段注解映射为前端可渲染的参数类型。"""
    annotation = _unwrap_annotated(_unwrap_optional(annotation))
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
        if (
            len(args) == 2
            and _unwrap_annotated(args[0]) is str
            and _unwrap_annotated(args[1]) is int
        ):
            return "model_weights"
        return "json"
    if origin in (list, tuple) or annotation in (list, tuple):
        return "json"
    return "json"


def _json_safe_default(value: Any) -> Any:
    """把 Pydantic 字段默认值转换为可 JSON 序列化的值。

    ``PydanticUndefined``（必填字段无默认值）转换为 ``None``；容器类型做浅拷贝，
    其他不可直接序列化的对象转为字符串。
    """
    if value is PydanticUndefined:
        return None
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, dict):
        return dict(value)
    return str(value)


def _extract_minimum(field: Any) -> float | None:
    """从 Pydantic FieldInfo.metadata 提取 ge / gt 约束。"""
    minimum: float | None = None
    for meta in field.metadata:
        ge = getattr(meta, "ge", None)
        gt = getattr(meta, "gt", None)
        if ge is not None:
            minimum = float(ge)
        elif gt is not None:
            minimum = float(gt)
    return minimum


def _build_parameter_schema(
    field_name: str, field: Any
) -> PolicyParameterSchema:
    """将单个 Pydantic 字段转换为前端可渲染的参数 Schema。

    Args:
        field_name: 参数模型中的字段名，作为表单参数 key。
        field: Pydantic ``FieldInfo``，提供注解、默认值、约束与
            ``json_schema_extra`` 渲染提示。

    Returns:
        包含参数类型、默认值、必填标记、最小值与步长的 Schema。
    """
    extra = field.json_schema_extra or {}
    kind = extra.get("kind") or _annotation_kind(field.annotation)

    if field.default is not PydanticUndefined:
        default = field.default
    elif field.default_factory is not None:
        default = field.default_factory()
    else:
        default = None

    minimum = _extract_minimum(field)
    if kind == "model_weights" and minimum is None:
        minimum = 1
    step = extra.get("step")
    if step is None and kind in ("model_weights", "integer"):
        step = 1

    return PolicyParameterSchema(
        key=field_name,
        kind=kind,
        default=_json_safe_default(default),
        required=field.is_required(),
        annotation=str(field.annotation),
        minimum=minimum,
        step=step,
    )


def _build_policy_schema(spec: PolicySpec) -> PolicySchema:
    """根据策略注册信息生成单个策略的完整参数 Schema。

    Args:
        spec: ``POLICY_SPECS`` 中的策略注册项，包含策略名、策略类与参数模型。

    Returns:
        策略名称、首行说明文档与全部参数 Schema 组成的响应模型。
    """
    params_model = spec.params_cls
    parameters = [
        _build_parameter_schema(field_name, field)
        for field_name, field in params_model.model_fields.items()
    ]

    doc = inspect.getdoc(spec.policy_cls) or ""
    description = doc.splitlines()[0].strip() if doc else ""

    return PolicySchema(
        name=spec.name,
        description=description,
        parameters=parameters,
    )


def build_policy_schemas() -> list[PolicySchema]:
    """返回所有核心已注册策略的参数 Schema。

    顺序直接沿用 ``POLICY_SPECS`` 的注册顺序，保证接口响应顺序稳定。

    Returns:
        每个已注册策略对应的 :class:`PolicySchema` 列表。
    """
    return [
        _build_policy_schema(POLICY_SPECS[name]) for name in POLICY_SPECS
    ]
