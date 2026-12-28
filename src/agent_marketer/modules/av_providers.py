"""Provider-agnostic Voice & Video generation routers (zero vendor lock-in)."""

from __future__ import annotations

import asyncio
import base64
import importlib
import importlib.util
import json
import mimetypes
import os
import re
import shutil
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol


@dataclass(frozen=True)
class VoiceResult:
    provider: str
    audio_path: Path
    voice: str
    dialect: str


@dataclass(frozen=True)
class VideoClipResult:
    provider: str
    clip_path: Path
    prompt: str
    duration_sec: float


class VoiceProvider(Protocol):
    name: str

    def is_available(self) -> bool: ...
    def synthesize(self, text: str, *, dialect: str, voice: str, out_path: Path) -> VoiceResult: ...


class VideoGenProvider(Protocol):
    name: str

    def is_available(self) -> bool: ...
    def produce_clip(
        self,
        prompt: str,
        *,
        duration_sec: float,
        aspect_ratio: str,
        out_path: Path,
        source_media: Path | None = None,
    ) -> VideoClipResult: ...


def _http_post_json(
    url: str,
    payload: dict[str, Any],
    *,
    headers: dict[str, str] | None = None,
    timeout: int = 120,
) -> tuple[bytes, dict[str, str]]:
    hdrs = {"Content-Type": "application/json", **(headers or {})}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=hdrs,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        return resp.read(), resp_headers


def _http_get_bytes(url: str, *, headers: dict[str, str] | None = None, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


class ExternalAudioFileProvider:
    """Pass-through provider for user-recorded or external studio WAV/MP3 files."""

    name = "external_file"

    def is_available(self) -> bool:
        return True

    def synthesize(self, text: str, *, dialect: str, voice: str, out_path: Path) -> VoiceResult:
        src = Path(voice)
        if not src.is_file():
            raise FileNotFoundError(f"External audio file not found: {src}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out_path)
        return VoiceResult(provider=self.name, audio_path=out_path, voice=src.name, dialect=dialect)


class EdgeTTSProvider:
    """Free neural TTS via edge-tts (supports 27+ Arabic dialects and global voices)."""

    name = "edge_tts"
    DEFAULT_VOICES = {
        "ar-EG": "ar-EG-SalmaNeural",
        "ar-SA": "ar-SA-ZariyahNeural",
        "ar-AE": "ar-AE-FatimaNeural",
        "ar-MSA": "ar-EG-ShakirNeural",
        "en-US": "en-US-JennyNeural",
    }

    def is_available(self) -> bool:
        return importlib.util.find_spec("edge_tts") is not None

    def synthesize(
        self,
        text: str,
        *,
        dialect: str,
        voice: str,
        out_path: Path,
        rate: str = "+0%",
        pitch: str = "+0Hz",
    ) -> VoiceResult:
        edge_tts = importlib.import_module("edge_tts")

        chosen_voice = voice or self.DEFAULT_VOICES.get(dialect, "ar-EG-SalmaNeural")
        out_path.parent.mkdir(parents=True, exist_ok=True)

        async def _run() -> None:
            comm = edge_tts.Communicate(text, chosen_voice, rate=rate, pitch=pitch)
            await comm.save(str(out_path))

        asyncio.run(_run())
        return VoiceResult(provider=self.name, audio_path=out_path, voice=chosen_voice, dialect=dialect)


class OpenAITTSProvider:
    """OpenAI-compatible /v1/audio/speech TTS provider."""

    name = "openai_tts"

    def __init__(self, api_key: str | None = None, base_url: str | None = None, model: str | None = None) -> None:
        self.api_key = (api_key or os.getenv("OPENAI_API_KEY", "")).strip()
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.model = (model or os.getenv("OPENAI_TTS_MODEL", "gpt-4o-mini-tts")).strip() or "gpt-4o-mini-tts"

    def is_available(self) -> bool:
        return bool(self.api_key)

    def synthesize(self, text: str, *, dialect: str, voice: str, out_path: Path) -> VoiceResult:
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is required for openai_tts.")
        chosen_voice = voice or "alloy"
        raw, _ = _http_post_json(
            f"{self.base_url}/audio/speech",
            {"model": self.model, "input": text, "voice": chosen_voice},
            headers={"Authorization": f"Bearer {self.api_key}"},
            timeout=60,
        )
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_bytes(raw)
        return VoiceResult(provider=self.name, audio_path=out_path, voice=chosen_voice, dialect=dialect)


class GeminiTTSProvider:
    """Gemini TTS via GEMINI_API_KEY (configurable model via GEMINI_TTS_MODEL)."""

    name = "gemini_tts"

    def __init__(self, api_key: str | None = None, model: str | None = None) -> None:
        self.api_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
        self.model = (model or os.getenv("GEMINI_TTS_MODEL", "gemini-2.5-flash-preview-tts")).strip() or "gemini-2.5-flash-preview-tts"

    def is_available(self) -> bool:
        return bool(self.api_key)

    def synthesize(
        self,
        text: str,
        *,
        dialect: str,
        voice: str,
        out_path: Path,
        style_prompt: str = "",
    ) -> VoiceResult:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is required for gemini_tts.")
        chosen_voice = voice or "Kore"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        prompt_text = f"{style_prompt}\n\n{text}" if style_prompt else text
        body: dict[str, Any] = {
            "contents": [{"parts": [{"text": prompt_text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": chosen_voice}}},
            },
        }
        raw_resp, _ = _http_post_json(url, body, headers={"x-goog-api-key": self.api_key}, timeout=60)
        data = json.loads(raw_resp.decode("utf-8"))
        part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
        raw_bytes = base64.b64decode(part["data"])
        mime = str(part.get("mimeType", "")).lower()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if "pcm" in mime or "l16" in mime:
            import wave

            m = re.search(r"rate=(\d+)", mime)
            sr = int(m.group(1)) if m else 24000
            wav_path = out_path.with_suffix(".wav")
            with wave.open(str(wav_path), "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sr)
                wf.writeframes(raw_bytes)
            out_path = wav_path
        else:
            out_path.write_bytes(raw_bytes)
        return VoiceResult(provider=self.name, audio_path=out_path, voice=chosen_voice, dialect=dialect)


class LocalFootageProvider:
    """Uses client-supplied or workspace raw video clips without external AI video APIs."""

    name = "local_footage"

    def is_available(self) -> bool:
        return True

    def produce_clip(
        self,
        prompt: str,
        *,
        duration_sec: float,
        aspect_ratio: str,
        out_path: Path,
        source_media: Path | None = None,
    ) -> VideoClipResult:
        if source_media is None or not Path(source_media).is_file():
            raise FileNotFoundError(f"Local footage source_media not found: {source_media}")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if Path(source_media).resolve() != out_path.resolve():
            shutil.copy2(source_media, out_path)
        return VideoClipResult(provider=self.name, clip_path=out_path, prompt=prompt, duration_sec=duration_sec)


class GeminiVeoProvider:
    """Google Gemini Veo REST API provider (predictLongRunning + bounded polling)."""

    name = "gemini_veo"
    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        *,
        poll_interval_sec: float = 5.0,
        max_polls: int = 36,
    ) -> None:
        self.api_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
        self.model = (model or os.getenv("GEMINI_VEO_MODEL", "veo-2.0-generate-001")).strip() or "veo-2.0-generate-001"
        self.poll_interval_sec = poll_interval_sec
        self.max_polls = max_polls

    def is_available(self) -> bool:
        return bool(self.api_key)

    def produce_clip(
        self,
        prompt: str,
        *,
        duration_sec: float,
        aspect_ratio: str,
        out_path: Path,
        source_media: Path | None = None,
    ) -> VideoClipResult:
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is required for gemini_veo.")

        instance: dict[str, Any] = {"prompt": prompt}
        if source_media is not None:
            src_path = Path(source_media)
            if not src_path.is_file():
                raise FileNotFoundError(
                    f"source_media not found for gemini_veo image-to-video: {src_path}. Refusing silent text-only fallback."
                )
            mime_type = mimetypes.guess_type(src_path.name)[0] or "image/jpeg"
            instance["image"] = {
                "bytesBase64Encoded": base64.b64encode(src_path.read_bytes()).decode("ascii"),
                "mimeType": mime_type,
            }

        clamped_dur = max(5, min(8, int(round(duration_sec))))
        payload = {
            "instances": [instance],
            "parameters": {
                "aspectRatio": aspect_ratio if aspect_ratio in ("16:9", "9:16") else "9:16",
                "durationSeconds": clamped_dur,
                "personGeneration": "allow_adult",
            },
        }
        headers = {"x-goog-api-key": self.api_key}
        start_url = f"{self.BASE_URL}/models/{self.model}:predictLongRunning"
        raw_start, _ = _http_post_json(start_url, payload, headers=headers, timeout=60)
        op = json.loads(raw_start.decode("utf-8"))
        op_name = op.get("name")
        if not op_name:
            raise RuntimeError(f"gemini_veo did not return an operation name: {op}")

        poll_url = f"{self.BASE_URL}/{str(op_name).lstrip('/')}"
        result = op
        for _ in range(self.max_polls):
            if result.get("done"):
                break
            time.sleep(self.poll_interval_sec)
            result = json.loads(_http_get_bytes(poll_url, headers=headers, timeout=60).decode("utf-8"))

        if not result.get("done"):
            raise TimeoutError(f"gemini_veo operation timed out after {self.max_polls} polls: {op_name}")
        if result.get("error"):
            raise RuntimeError(f"gemini_veo generation failed: {result['error']}")

        samples = (
            result.get("response", {})
            .get("generateVideoResponse", {})
            .get("generatedSamples", [])
        )
        if not samples:
            raise RuntimeError(f"gemini_veo completed with no generatedSamples: {result}")

        video_obj = samples[0].get("video") or {}
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if video_obj.get("bytesBase64Encoded"):
            out_path.write_bytes(base64.b64decode(video_obj["bytesBase64Encoded"]))
        elif video_obj.get("uri"):
            video_bytes = _http_get_bytes(str(video_obj["uri"]), headers=headers, timeout=180)
            out_path.write_bytes(video_bytes)
        else:
            raise RuntimeError(f"gemini_veo sample missing video uri/bytes: {video_obj}")

        return VideoClipResult(provider=self.name, clip_path=out_path, prompt=prompt, duration_sec=float(clamped_dur))


class CustomHttpVideoProvider:
    """Configurable HTTP POST JSON video generation provider (CUSTOM_VIDEO_ENDPOINT)."""

    name = "custom_http"

    def __init__(self, endpoint: str | None = None, api_key: str | None = None) -> None:
        self.endpoint = (endpoint if endpoint is not None else os.getenv("CUSTOM_VIDEO_ENDPOINT", "")).strip()
        self.api_key = (api_key if api_key is not None else os.getenv("CUSTOM_VIDEO_API_KEY", "")).strip()

    def is_available(self) -> bool:
        return bool(self.endpoint)

    def produce_clip(
        self,
        prompt: str,
        *,
        duration_sec: float,
        aspect_ratio: str,
        out_path: Path,
        source_media: Path | None = None,
    ) -> VideoClipResult:
        if not self.endpoint:
            raise RuntimeError("CUSTOM_VIDEO_ENDPOINT is required for custom_http video generation.")
        payload: dict[str, Any] = {
            "prompt": prompt,
            "duration_sec": duration_sec,
            "aspect_ratio": aspect_ratio,
        }
        if source_media is not None:
            src_path = Path(source_media)
            if not src_path.is_file():
                raise FileNotFoundError(
                    f"source_media not found for custom_http: {src_path}. Refusing silent text-only fallback."
                )
            mime_type = mimetypes.guess_type(src_path.name)[0] or "application/octet-stream"
            payload["source_media_base64"] = base64.b64encode(src_path.read_bytes()).decode("ascii")
            payload["source_media_mime"] = mime_type

        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        raw, resp_headers = _http_post_json(self.endpoint, payload, headers=headers, timeout=180)
        ctype = resp_headers.get("content-type", "").lower()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if "video/" in ctype or "application/octet-stream" in ctype:
            out_path.write_bytes(raw)
        else:
            data = json.loads(raw.decode("utf-8"))
            if data.get("video_base64"):
                out_path.write_bytes(base64.b64decode(data["video_base64"]))
            elif data.get("video_url"):
                out_path.write_bytes(_http_get_bytes(str(data["video_url"]), headers=headers, timeout=180))
            elif data.get("clip_path"):
                src = Path(str(data["clip_path"]))
                if not src.is_file():
                    raise FileNotFoundError(f"Returned clip_path not found: {src}")
                shutil.copy2(src, out_path)
            else:
                raise RuntimeError(f"custom_http response missing video_url/video_base64/clip_path: {data}")

        return VideoClipResult(provider=self.name, clip_path=out_path, prompt=prompt, duration_sec=duration_sec)


class ExternalVideoProviderAdapter:
    """Generic descriptor / optional HTTP relay adapter (e.g. Google Flow Asset-First Gate)."""

    def __init__(self, name: str, endpoint_env: str | None = None) -> None:
        self.name = name
        self.endpoint_env = endpoint_env

    def is_available(self) -> bool:
        if not self.endpoint_env:
            return False
        return bool(os.getenv(self.endpoint_env, "").strip())

    def produce_clip(
        self,
        prompt: str,
        *,
        duration_sec: float,
        aspect_ratio: str,
        out_path: Path,
        source_media: Path | None = None,
    ) -> VideoClipResult:
        endpoint = os.getenv(self.endpoint_env, "").strip() if self.endpoint_env else ""
        if endpoint:
            return CustomHttpVideoProvider(endpoint=endpoint).produce_clip(
                prompt,
                duration_sec=duration_sec,
                aspect_ratio=aspect_ratio,
                out_path=out_path,
                source_media=source_media,
            )
        if source_media and Path(source_media).is_file():
            out_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_media, out_path)
            return VideoClipResult(provider=self.name, clip_path=out_path, prompt=prompt, duration_sec=duration_sec)
        raise RuntimeError(
            f"Video provider '{self.name}' requires GOOGLE_FLOW_ENDPOINT or Asset-First browser generation using flow_workflow_spec.json."
        )


class VoiceProviderRouter:
    """Routes TTS requests across registered VoiceProviders with configurable VOICE_PROVIDER_ORDER."""

    def __init__(self) -> None:
        self._providers: dict[str, VoiceProvider] = {}
        self.register(EdgeTTSProvider())
        self.register(GeminiTTSProvider())
        self.register(OpenAITTSProvider())
        self.register(ExternalAudioFileProvider())

    def register(self, provider: VoiceProvider) -> None:
        self._providers[provider.name] = provider

    def list_providers(self) -> list[dict[str, Any]]:
        notes = {
            "edge_tts": "Free neural TTS (supports rate/pitch tuning)",
            "gemini_tts": "Gemini TTS with persona, dialect & delivery direction",
            "openai_tts": "OpenAI /v1/audio/speech TTS (configurable OPENAI_TTS_MODEL)",
            "external_file": "User-supplied studio WAV/MP3 voiceover",
        }
        return [
            {"name": p.name, "available": p.is_available(), "notes": notes.get(p.name, "")}
            for p in self._providers.values()
        ]

    def resolve(self, preferred: str = "auto") -> VoiceProvider:
        if preferred == "auto":
            preferred = os.getenv("DEFAULT_VOICE_PROVIDER", "auto").strip() or "auto"
        if preferred != "auto":
            if preferred not in self._providers:
                raise ValueError(f"Unknown voice provider: {preferred!r}")
            return self._providers[preferred]
        env_order = os.getenv("VOICE_PROVIDER_ORDER", "edge_tts,gemini_tts,openai_tts,external_file")
        order = [n.strip() for n in env_order.split(",") if n.strip()]
        for name in (*order, "edge_tts", "gemini_tts", "openai_tts", "external_file"):
            prov = self._providers.get(name)
            if prov and prov.is_available():
                return prov
        raise RuntimeError("No VoiceProvider is currently available.")


class VideoProviderRouter:
    """Routes video clip generation/sourcing across Local, Google Flow, Gemini Veo, or Custom HTTP."""

    def __init__(self) -> None:
        self._providers: dict[str, VideoGenProvider] = {}
        self.register(LocalFootageProvider())
        self.register(ExternalVideoProviderAdapter("google_flow", "GOOGLE_FLOW_ENDPOINT"))
        self.register(GeminiVeoProvider())
        self.register(CustomHttpVideoProvider())

    def register(self, provider: VideoGenProvider) -> None:
        self._providers[provider.name] = provider

    def list_providers(self) -> list[dict[str, Any]]:
        modes = {
            "local_footage": ("local", "Client photos/videos + 2x zoompan + deterministic RGBA overlays (0 credits)"),
            "google_flow": ("web_or_api", "Google Flow (Asset-First Gate via browser or GOOGLE_FLOW_ENDPOINT)"),
            "gemini_veo": ("api", "Gemini Veo REST API (predictLongRunning via GEMINI_API_KEY)"),
            "custom_http": ("api", "Custom HTTP POST endpoint (CUSTOM_VIDEO_ENDPOINT)"),
        }
        out: list[dict[str, Any]] = []
        for p in self._providers.values():
            channel, note = modes.get(p.name, ("external", ""))
            out.append({"name": p.name, "available": p.is_available(), "channel": channel, "notes": note})
        return out

    def resolve(self, preferred: str = "local_footage") -> VideoGenProvider:
        if preferred not in self._providers:
            raise ValueError(f"Unknown video provider: {preferred!r}")
        return self._providers[preferred]
