"""Adapters de modelos para Minecraft AI Animation Studio.

Los proveedores reciben instrucciones y un prompt. Devuelven texto; nunca
ejecutan comandos ni modifican archivos directamente.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Protocol


class ProviderError(RuntimeError):
    """Error controlado al consultar un proveedor de IA."""


class TextProvider(Protocol):
    name: str

    def generate(self, *, instructions: str, prompt: str) -> str:
        """Genera el contenido de un entregable sin ejecutar herramientas."""


class MockProvider:
    """Proveedor determinista para pruebas del orquestador; no genera contenido real."""

    name = "mock"

    def generate(self, *, instructions: str, prompt: str) -> str:
        del instructions, prompt
        return (
            "# ENTREGABLE DE PRUEBA — MOCK\n\n"
            "Este archivo fue creado por MockProvider para comprobar el runtime. "
            "No contiene decisiones creativas reales y no debe aprobarse ni "
            "utilizarse como material de producción.\n"
        )


class OpenAIResponsesProvider:
    """Adaptador mínimo para la API Responses de OpenAI usando solo stdlib."""

    name = "openai-responses"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        timeout: int = 180,
        max_output_tokens: int = 6000,
    ) -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model or os.getenv("OPENAI_MODEL")
        self.base_url = (base_url or os.getenv(
            "OPENAI_BASE_URL", "https://api.openai.com/v1"
        )).rstrip("/")
        self.timeout = timeout
        self.max_output_tokens = max_output_tokens

        if not self.api_key:
            raise ProviderError(
                "Falta OPENAI_API_KEY. Configura la variable de entorno; "
                "no guardes la clave en Git."
            )
        if not self.model:
            raise ProviderError(
                "Falta OPENAI_MODEL. Define el identificador del modelo que "
                "tengas habilitado para tu cuenta."
            )
        if self.timeout <= 0:
            raise ValueError("timeout debe ser mayor que cero.")

    @staticmethod
    def extract_text(payload: dict) -> str:
        direct = payload.get("output_text")
        if isinstance(direct, str) and direct.strip():
            return direct.strip()

        chunks: list[str] = []
        for item in payload.get("output", []):
            if not isinstance(item, dict) or item.get("type") != "message":
                continue
            for part in item.get("content", []):
                if (
                    isinstance(part, dict)
                    and part.get("type") == "output_text"
                    and isinstance(part.get("text"), str)
                ):
                    chunks.append(part["text"])
        return "\n".join(chunks).strip()

    def generate(self, *, instructions: str, prompt: str) -> str:
        body = {
            "model": self.model,
            "instructions": instructions,
            "input": prompt,
            "max_output_tokens": self.max_output_tokens,
        }
        request = urllib.request.Request(
            self.base_url + "/responses",
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Authorization": "Bearer " + self.api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:2000]
            raise ProviderError(
                f"OpenAI Responses API devolvió HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise ProviderError(f"No se pudo conectar con el proveedor: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("El proveedor devolvió una respuesta no válida.") from exc

        status = payload.get("status")
        if status not in (None, "completed"):
            detail = payload.get("incomplete_details") or payload.get("error") or status
            raise ProviderError(f"La generación no terminó correctamente: {detail}")

        text = self.extract_text(payload)
        if not text:
            raise ProviderError("El proveedor terminó sin devolver texto utilizable.")
        return text

class OllamaResponsesProvider:
    """Adaptador local para Ollama mediante su endpoint OpenAI-compatible Responses."""

    name = "ollama-responses"

    def __init__(
        self,
        *,
        model: str | None = None,
        base_url: str | None = None,
        timeout: int = 600,
        max_output_tokens: int = 6000,
    ) -> None:
        self.model = model or os.getenv("OLLAMA_MODEL")
        self.base_url = (base_url or os.getenv(
            "OLLAMA_BASE_URL", "http://localhost:11434/v1"
        )).rstrip("/")
        self.timeout = timeout
        self.max_output_tokens = max_output_tokens
        if not self.model:
            raise ProviderError(
                "Falta OLLAMA_MODEL. Define el nombre de un modelo que ya tengas "
                "descargado en Ollama."
            )
        if self.timeout <= 0:
            raise ValueError("timeout debe ser mayor que cero.")

    def generate(self, *, instructions: str, prompt: str) -> str:
        body = {
            "model": self.model,
            "instructions": instructions,
            "input": prompt,
            "max_output_tokens": self.max_output_tokens,
        }
        request = urllib.request.Request(
            self.base_url + "/responses",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:2000]
            raise ProviderError(
                f"Ollama devolvió HTTP {exc.code}: {detail}"
            ) from exc
        except urllib.error.URLError as exc:
            raise ProviderError(
                "No se pudo conectar con Ollama. Comprueba que el servidor esté "
                f"activo en {self.base_url}: {exc}"
            ) from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("Ollama devolvió una respuesta no válida.") from exc

        status = payload.get("status")
        if status not in (None, "completed"):
            detail = payload.get("incomplete_details") or payload.get("error") or status
            raise ProviderError(f"Ollama no terminó la generación: {detail}")

        text = OpenAIResponsesProvider.extract_text(payload)
        if not text:
            raise ProviderError("Ollama terminó sin devolver texto utilizable.")
        return text

