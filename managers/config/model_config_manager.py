"""模型配置管理器。

提供模型配置专属操作（如模型测试、提供商/模型枚举）。
"""

from __future__ import annotations

import asyncio
from pathlib import Path

import httpx
import openai

from src.app.plugin_system.api import llm_api
from src.app.plugin_system.api.log_api import get_logger
from src.core.config.model_config import APIProviderSection, ModelConfig, init_model_config
from src.kernel.llm import (
    LLMAPIError, LLMConfigurationError, LLMProviderUnavailableError, LLMTimeoutError,
)

from ...utils.config_types import (
    ModelTestRequest, ModelTestResult, RemoteModelListRequest,
    RemoteModelOption, PolicySchema,
)
from ...utils.model_test import run_model_test
from ...utils.policy_schema import build_policy_schemas
from ...utils.response import BaseResponse

logger = get_logger("model_config_manager")

REMOTE_MODEL_TIMEOUT = 15.0


class ModelConfigManager:
    """模型配置管理器。

    提供模型配置的专属操作，如模型测试和枚举。
    读写操作委托给 MainConfigManager。
    """

    def __init__(self) -> None:
        """初始化管理器。"""
        self.model_config_path = Path("config/model.toml")

    async def list_remote_models(
        self, request: RemoteModelListRequest
    ) -> BaseResponse[list[RemoteModelOption]]:
        """使用页面供应商配置快照查询远端模型清单。

        Args:
            request: 当前供应商配置快照。
        Returns:
            成功时包含去重排序后的模型列表；失败时只包含本地生成的安全文案。
            不保存配置、不改变密钥轮询状态，整次查询受统一时限约束。
        """
        try:
            models = await self._list_snapshot_models(request)
        except LLMProviderUnavailableError:
            return BaseResponse.error(
                code=400,
                message="当前供应商的客户端类型不支持获取模型列表，请手动输入模型 ID。",
            )
        except LLMConfigurationError:
            return BaseResponse.error(
                code=400,
                message="供应商配置或客户端不可用，请检查配置后重试或手动输入模型 ID。",
            )
        except (TimeoutError, LLMTimeoutError, openai.APITimeoutError, httpx.TimeoutException):
            return BaseResponse.error(
                code=504, message="获取模型列表超时，请重试或手动输入模型 ID。"
            )
        except ValueError:
            return BaseResponse.error(
                code=400,
                message="供应商配置无效，请检查地址和 API 密钥后重试或手动输入模型 ID。",
            )
        except LLMAPIError as error:
            return self._remote_model_error(error.status_code)
        except (openai.APIConnectionError, httpx.HTTPError):
            return BaseResponse.error(
                code=502, message="无法连接供应商，请检查地址、网络或证书后重试。"
            )
        except Exception as error:
            status_code = getattr(error, "status_code", None)
            if isinstance(status_code, int):
                return self._remote_model_error(status_code)
            logger.error(f"获取远程模型列表失败，异常类型: {type(error).__name__}")
            return BaseResponse.error(
                code=500, message="获取模型列表失败，请稍后重试或手动输入模型 ID。"
            )

        options: dict[str, RemoteModelOption] = {}
        for item in models:
            identifier = str(getattr(item, "model_id", "") or "").strip()
            if not identifier or identifier in options:
                continue
            display_name = getattr(item, "display_name", None)
            if isinstance(display_name, str):
                display_name = display_name.strip() or None
            else:
                display_name = None
            options[identifier] = RemoteModelOption(id=identifier, display_name=display_name)

        return BaseResponse.ok(
            data=sorted(options.values(), key=lambda option: (option.id.casefold(), option.id)),
            message="获取远程模型列表成功",
        )

    @staticmethod
    async def _list_snapshot_models(request: RemoteModelListRequest):
        """用临时供应商配置调用核心模型客户端的模型清单能力。"""
        base_url = request.base_url.strip()
        if not base_url:
            raise ValueError("供应商地址不能为空")

        keys = [request.api_key] if isinstance(request.api_key, str) else request.api_key
        api_key = next(
            (value.strip() for value in (keys or []) if isinstance(value, str) and value.strip()),
            "",
        )
        if not api_key or any(ord(char) < 32 or ord(char) == 127 for char in api_key):
            raise ValueError("API 密钥无效")

        provider = APIProviderSection(
            name="webui-remote-models",
            base_url=base_url,
            api_key=api_key,
            client_type=request.client_type,
        )
        return await llm_api.list_provider_models(provider, timeout=REMOTE_MODEL_TIMEOUT)

    @staticmethod
    def _remote_model_error(status_code: int | None) -> BaseResponse[list[RemoteModelOption]]:
        """将核心模型客户端返回的上游状态映射为安全文案。"""
        if status_code in {401, 403}:
            message = "供应商认证失败，请检查 API 密钥和模型列表访问权限。"
        elif status_code == 404:
            message = "供应商未提供此模型列表接口，请检查基础地址或手动输入模型 ID。"
        elif status_code == 429:
            message = "供应商请求过于频繁，请稍后重试或手动输入模型 ID。"
        elif isinstance(status_code, int) and 300 <= status_code < 400:
            message = "模型列表接口返回重定向，请直接配置最终供应商地址后重试。"
        elif isinstance(status_code, int):
            message = f"获取模型列表失败，供应商返回 HTTP {status_code}。"
        else:
            message = "供应商返回了无法识别的模型列表，请重试或手动输入模型 ID。"
        return BaseResponse.error(code=502, message=message)

    async def reload_config(self) -> None:
        """热重载模型配置。

        通过重新调用 ``init_model_config`` 触发 ModelConfig 重新从文件加载，
        同时更新全局单例。``ModelConfig.model_post_init`` 会自动重建内部缓存。
        """
        try:
            # init_model_config 会覆盖 _global_model_config 单例
            # 放到线程中执行避免阻塞事件循环（其内部为同步文件 I/O）
            await asyncio.to_thread(init_model_config, str(self.model_config_path))
            logger.info("模型配置已热重载")
        except Exception as e:
            logger.error(f"热重载模型配置失败: {e}")
            raise ValueError(f"热重载模型配置失败: {e}")

    async def test_model(self, request: ModelTestRequest) -> ModelTestResult:
        """使用页面快照测试连通性，不保存配置或热重载运行时。

        Args:
            request: 测试请求；provider/model 成对提供时优先使用页面值，
                均未提供时兼容旧客户端，按名称读取已保存配置。

        Returns:
            测试结果

        Raises:
            ValueError: 快照不完整、不一致，或已保存的配置不存在。
        """
        if request.provider is not None or request.model is not None:
            # 不把不完整的页面数据与磁盘配置混用，也不回退到同名旧配置。
            if request.provider is None or request.model is None:
                raise ValueError("测试时必须同时提供供应商和模型配置")
            provider = request.provider
            model = request.model
            if provider.name != request.provider_name:
                raise ValueError("供应商配置与测试的供应商名称不一致")
            if model.name != request.model_name:
                raise ValueError("模型配置与测试的模型名称不一致")
            if model.api_provider != provider.name:
                raise ValueError("模型所属供应商与测试的供应商不一致")
        else:
            # 旧请求仅包含名称，继续使用已保存的配置。
            model_config = ModelConfig.load(self.model_config_path)
            try:
                provider = model_config.get_provider(request.provider_name)
            except KeyError:
                raise ValueError(f"提供商不存在: {request.provider_name}")

            model = next(
                (m for m in model_config.models
                 if m.name == request.model_name and m.api_provider == request.provider_name),
                None,
            )
            if model is None:
                raise ValueError(
                    f"模型不存在: {request.model_name} (提供商: {request.provider_name})"
                )

        if not provider.base_url.strip():
            raise ValueError("供应商 API 地址不能为空")
        if not model.model_identifier.strip():
            raise ValueError("模型标识符不能为空")

        # 执行测试
        try:
            # 测试仅使用首个非空密钥，不改变运行时密钥轮询状态。
            api_keys = provider.api_key if isinstance(provider.api_key, list) else [provider.api_key]
            api_key = next((key.strip() for key in api_keys if key.strip()), "")
            if not api_key:
                raise ValueError("供应商 API 密钥不能为空")

            # 临时客户端必须关闭；整次测试受同一个超时时限约束。
            async with asyncio.timeout(request.timeout):
                return await run_model_test(request, provider, model, api_key)

        except Exception as e:
            error_message = (
                f"模型测试超时（{request.timeout} 秒）"
                if isinstance(e, (TimeoutError, openai.APITimeoutError))
                else str(e)
            )
            logger.error(f"模型测试失败: {error_message}")
            return ModelTestResult(
                success=False,
                response_text=None,
                latency_ms=None,
                error_message=error_message,
                model_identifier=model.model_identifier,
                provider_base_url=provider.base_url,
                test_type=request.test_type,
            )

    async def list_providers(self) -> list[str]:
        """获取所有提供商名称列表。

        Returns:
            提供商名称列表
        """
        model_config = ModelConfig.load(self.model_config_path)
        return [p.name for p in model_config.api_providers]

    async def list_models(self, provider_name: str | None = None) -> list[str]:
        """获取模型名称列表。

        Args:
            provider_name: 提供商名称（不指定则返回所有模型）

        Returns:
            模型名称列表
        """
        model_config = ModelConfig.load(self.model_config_path)

        if provider_name:
            return [
                m.name for m in model_config.models if m.api_provider == provider_name
            ]
        else:
            return [m.name for m in model_config.models]

    async def list_policy_schemas(self) -> list[PolicySchema]:
        """从核心策略的 Pydantic 参数模型生成调度策略参数 Schema。"""
        return await asyncio.to_thread(build_policy_schemas)


# ===== 单例模式 =====

_model_config_manager: ModelConfigManager | None = None


def get_model_config_manager() -> ModelConfigManager:
    """获取模型配置管理器单例。

    Returns:
        模型配置管理器实例
    """
    global _model_config_manager
    if _model_config_manager is None:
        _model_config_manager = ModelConfigManager()
    return _model_config_manager
