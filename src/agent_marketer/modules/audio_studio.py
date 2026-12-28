"""Native Audio & Voice-Over Studio Service (3-Layer Mix, SFX, Dialect VO & LUFS Mastering)."""

from __future__ import annotations

import importlib
import re
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from agent_marketer.core.safety import SafetyManager
from agent_marketer.modules.av_providers import VoiceProviderRouter


def _resolve_ffmpeg() -> str:
    try:
        mod = importlib.import_module("imageio_ffmpeg")
        return str(mod.get_ffmpeg_exe())
    except Exception:
        return shutil.which("ffmpeg") or "ffmpeg"


def probe_audio_duration(path: Path) -> float:
    """Measure audio duration in seconds without requiring ffprobe (wave + ffmpeg stderr fallback)."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Audio file not found: {p}")
    if p.suffix.lower() == ".wav":
        try:
            with wave.open(str(p), "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                if rate > 0:
                    return round(frames / float(rate), 3)
        except Exception:
            pass
    ffmpeg = _resolve_ffmpeg()
    res = subprocess.run([ffmpeg, "-i", str(p)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr or "")
    if m:
        hh, mm, ss = int(m.group(1)), int(m.group(2)), float(m.group(3))
        return round(hh * 3600 + mm * 60 + ss, 3)
    return 0.0


class _VoScriptDraft(BaseModel):
    hook: str
    body: str
    cta: str


class AudioStudioService:
    """Brand-agnostic Voiceover, SFX, and Broadcast Mastering engine."""

    WORD_BUDGETS: dict[int, tuple[int, int]] = {
        15: (28, 42),
        30: (60, 80),
        60: (120, 155),
    }

    VOICE_PERSONAS: dict[str, str] = {
        "Puck": "Energetic, sharp, lively young male commercial voiceover for high-converting Reels and social ads. Fast hook punch.",
        "Charon": "Deep, resonant, charismatic commercial male voiceover artist. Authoritative, cinematic warmth with dramatic vocal weight.",
        "Alnilam": "Rich, deep, professional, authoritative male commercial voiceover with trustworthy weight.",
        "Fenrir": "Grounded, mature, trustworthy male narrator. Steady, confident, reassuring tone.",
        "Kore": "Warm, expressive, persuasive female commercial narrator. Crystal-clear articulation and confident close.",
        "Zephyr": "Smooth, modern, friendly female marketing voiceover with natural conversational rhythm.",
    }

    DELIVERY_STYLES: dict[str, str] = {
        "reels": "Punchy, high-energy social media ad pacing. Hit the opening hook fast, keep momentum brisk and crisp through the middle offer, and land the final CTA with exciting momentum.",
        "suspense": "Dramatic suspense, intrigue, and deliberate pacing to stop the listener scrolling, transitioning into a warm persuasive close.",
        "authority": "Measured, calm, expert authority with reassuring certainty and warm close.",
    }

    DIALECT_DIRECTIONS: dict[str, str] = {
        "ar-EG": "Authentic Egyptian colloquial Arabic (Cairo dialect). Natural Cairo pronunciation and conversational rhythm. Never sound like stiff MSA.",
        "ar-SA": "Authentic Saudi Arabian colloquial Arabic dialect. Confident Gulf commercial cadence.",
        "ar-AE": "Authentic Emirati Arabic dialect. Polished, warm Gulf commercial pronunciation.",
        "ar-MSA": "Clear, modern, broadcast-grade Modern Standard Arabic.",
    }

    MASTERING_PRESETS: dict[str, str] = {
        "broadcast": "highpass=f=85,lowshelf=f=150:g=3.2,equalizer=f=3800:width_type=q:width=1.1:g=2.8,acompressor=threshold=-18dB:ratio=3.2:attack=4:release=140,volume=1.16",
        "punchy": "highpass=f=85,lowshelf=f=150:g=1.5,equalizer=f=3200:width_type=q:width=1.1:g=4.2,acompressor=threshold=-22dB:ratio=4.5:attack=4:release=140,volume=1.28",
        "raw": "anull",
    }

    @classmethod
    def build_voice_direction(cls, *, persona: str = "Puck", delivery_style: str = "reels", dialect: str = "ar-EG") -> str:
        """Compose a unified commercial voiceover direction prompt."""
        p_dir = cls.VOICE_PERSONAS.get(persona, "")
        d_dir = cls.DELIVERY_STYLES.get(delivery_style, cls.DELIVERY_STYLES["reels"])
        l_dir = cls.DIALECT_DIRECTIONS.get(dialect, "")
        return " ".join(part for part in (l_dir, p_dir, d_dir) if part).strip()

    def __init__(
        self,
        safety: SafetyManager,
        ai_engine: Any = None,
        voice_router: VoiceProviderRouter | None = None,
    ) -> None:
        self.safety = safety
        self.ai = ai_engine
        self.voice_router = voice_router or VoiceProviderRouter()

    def build_script_spec(
        self,
        *,
        hook: str,
        body: str,
        cta: str,
        duration_sec: int = 15,
        dialect: str = "ar-EG",
    ) -> dict[str, Any]:
        """Validate a 3-part VO script against Rhythmic Duration Budgets."""
        full_text = f"{hook.strip()} {body.strip()} {cta.strip()}".strip()
        words = len(full_text.split())
        low, high = self.WORD_BUDGETS.get(duration_sec, (25, 160))
        return {
            "dialect": dialect,
            "duration_sec": duration_sec,
            "hook": hook.strip(),
            "body": body.strip(),
            "cta": cta.strip(),
            "full_text": full_text,
            "word_count": words,
            "word_budget": [low, high],
            "budget_ok": low <= words <= high,
        }

    def generate_vo_script(self, brief: dict[str, Any]) -> dict[str, Any]:
        """Generate a structured 3-part ad script via AIEngine.generate_structured() or deterministic fallback."""
        duration_sec = int(brief.get("duration_sec", 15))
        dialect = str(brief.get("dialect", "ar-EG"))
        offer = str(brief.get("offer") or brief.get("topic") or "")
        cta_text = str(brief.get("cta") or "")
        low, high = self.WORD_BUDGETS.get(duration_sec, (25, 160))

        if self.ai is not None and hasattr(self.ai, "generate_structured"):
            try:
                _resp, draft = self.ai.generate_structured(
                    system_prompt=(
                        "You are a commercial scriptwriter. Return ONLY JSON with keys: hook, body, cta. "
                        f"Match dialect {dialect} authentically and keep total length between {low} and {high} words."
                    ),
                    user_prompt=f"Duration: {duration_sec}s. Offer/Topic: {offer}. CTA goal: {cta_text}.",
                    response_model=_VoScriptDraft,
                    task="vo_script_generation",
                )
                return self.build_script_spec(
                    hook=draft.hook,
                    body=draft.body,
                    cta=draft.cta,
                    duration_sec=duration_sec,
                    dialect=dialect,
                )
            except Exception:
                pass

        return self.build_script_spec(
            hook=str(brief.get("hook") or offer),
            body=str(brief.get("body") or offer),
            cta=cta_text or offer,
            duration_sec=duration_sec,
            dialect=dialect,
        )

    def synthesize_vo(
        self,
        text: str,
        out_wav: Path,
        *,
        dialect: str = "ar-EG",
        voice: str = "",
        provider: str = "auto",
        apply_hpf: bool = True,
        mastering: str = "broadcast",
        rate: str = "+0%",
        pitch: str = "+0Hz",
        persona: str = "Puck",
        delivery_style: str = "reels",
    ) -> dict[str, Any]:
        """Synthesize voiceover and apply vocal mastering (EQ + warmth + presence + compression)."""
        out_wav = Path(out_wav)
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        raw_path = out_wav.with_name(out_wav.stem + "_raw.mp3")
        prov = self.voice_router.resolve(provider)
        direction = self.build_voice_direction(persona=persona, delivery_style=delivery_style, dialect=dialect)

        if prov.name == "edge_tts":
            res = prov.synthesize(text, dialect=dialect, voice=voice, out_path=raw_path, rate=rate, pitch=pitch)  # type: ignore[call-arg]
        elif prov.name == "gemini_tts":
            res = prov.synthesize(text, dialect=dialect, voice=voice or persona, out_path=raw_path, style_prompt=direction)  # type: ignore[call-arg]
        else:
            res = prov.synthesize(text, dialect=dialect, voice=voice, out_path=raw_path)

        ffmpeg = _resolve_ffmpeg()
        preset_key = mastering if apply_hpf else "raw"
        af = self.MASTERING_PRESETS.get(preset_key, self.MASTERING_PRESETS["broadcast"])
        subprocess.run(
            [ffmpeg, "-y", "-i", str(res.audio_path), "-af", af, "-ar", "44100", "-ac", "2", str(out_wav)],
            check=True,
            capture_output=True,
        )
        for cleanup in (raw_path, res.audio_path):
            if cleanup.exists() and cleanup.resolve() != out_wav.resolve():
                cleanup.unlink(missing_ok=True)
        duration_sec = probe_audio_duration(out_wav)
        return {
            "provider": res.provider,
            "voice": res.voice,
            "dialect": res.dialect,
            "mastering": preset_key,
            "wav_path": str(out_wav),
            "duration_sec": duration_sec,
        }

    @staticmethod
    def synthesize_sfx(kind: str, out_wav: Path) -> Path:
        """Synthesize crisp broadcast SFX (whoosh, pop, ding, riser) via FFmpeg."""
        out_wav = Path(out_wav)
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg = _resolve_ffmpeg()
        k = kind.lower().strip()
        if k == "whoosh":
            src = "anoisesrc=d=0.45:c=pink:a=0.45"
            af = "bandpass=f=900:width_type=h:w=1200,afade=t=in:ss=0:d=0.18,afade=t=out:st=0.22:d=0.23"
        elif k == "pop":
            src = "aevalsrc=sin(2*PI*(520-320*t/0.12)*t)*exp(-22*t):d=0.14"
            af = "volume=0.8"
        elif k == "ding":
            src = "aevalsrc=(0.6*sin(2*PI*1046.5*t)+0.4*sin(2*PI*1567.98*t))*exp(-4.5*t):d=0.75"
            af = "volume=0.7"
        elif k == "riser":
            src = "aevalsrc=sin(2*PI*(220+660*t/1.2)*t)*0.35:d=1.2"
            af = "afade=t=in:ss=0:d=0.8,afade=t=out:st=1.0:d=0.2"
        else:
            raise ValueError(f"Unsupported SFX kind: {kind!r}")

        subprocess.run(
            [ffmpeg, "-y", "-f", "lavfi", "-i", src, "-af", af, "-ar", "44100", "-ac", "2", str(out_wav)],
            check=True,
            capture_output=True,
        )
        return out_wav

    @staticmethod
    def synthesize_bgm_bed(duration_sec: float, out_wav: Path, *, volume: float = 0.22) -> Path:
        """Synthesize a clean ambient chord groove bed when no external BGM track is supplied."""
        out_wav = Path(out_wav)
        out_wav.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg = _resolve_ffmpeg()
        expr = (
            "(0.35*sin(2*PI*220*t)+0.25*sin(2*PI*277.18*t)+0.25*sin(2*PI*329.63*t)"
            "+0.15*sin(2*PI*440*t))*(0.7+0.3*sin(2*PI*1.8*t))"
        )
        subprocess.run(
            [
                ffmpeg, "-y", "-f", "lavfi",
                "-i", f"aevalsrc={expr}:d={duration_sec}",
                "-af", f"lowpass=f=1800,volume={volume},afade=t=in:ss=0:d=0.5,afade=t=out:st={max(0.0, duration_sec - 0.8)}:d=0.8",
                "-ar", "44100", "-ac", "2", str(out_wav),
            ],
            check=True,
            capture_output=True,
        )
        return out_wav

    def master_three_layer_audio(
        self,
        *,
        vo_wav: Path,
        out_audio: Path,
        duration_sec: float | None = 15.0,
        bgm_path: Path | None = None,
        sfx_events: list[dict[str, Any]] | None = None,
        target_lufs: float | None = None,
        bgm_volume: float = 0.22,
        duck_ratio: float = 6.0,
        keep_temp: bool = False,
    ) -> dict[str, Any]:
        """Mix VO + ducked BGM (sidechaincompress) + timed SFX with peak-safe limiting or optional LUFS normalization."""
        out_audio = Path(out_audio)
        out_audio.parent.mkdir(parents=True, exist_ok=True)
        ffmpeg = _resolve_ffmpeg()
        eff_dur = float(duration_sec) if duration_sec is not None else max(1.0, probe_audio_duration(Path(vo_wav)) + 0.5)

        work_dir = out_audio.parent / "_audio_tmp"
        work_dir.mkdir(parents=True, exist_ok=True)
        try:
            use_external_bgm = bool(bgm_path and Path(bgm_path).is_file())
            bgm = Path(bgm_path) if use_external_bgm else self.synthesize_bgm_bed(eff_dur, work_dir / "bgm_bed.wav", volume=bgm_volume)

            inputs = ["-i", str(vo_wav), "-i", str(bgm)]
            filter_parts = [
                f"[0:a]apad=whole_dur={eff_dur},asplit=2[vo_sc][vo_mix]",
                f"[1:a]aloop=loop=-1:size=2000000,atrim=0:{eff_dur},asetpts=PTS-STARTPTS[bgm_trim]",
                f"[bgm_trim][vo_sc]sidechaincompress=threshold=0.02:ratio={duck_ratio}:attack=15:release=250[bgm_duck]",
            ]

            mix_labels = ["[vo_mix]", "[bgm_duck]"]
            for idx, ev in enumerate(sfx_events or [], start=2):
                sfx_file = self.synthesize_sfx(str(ev["kind"]), work_dir / f"sfx_{idx}.wav")
                inputs.extend(["-i", str(sfx_file)])
                delay_ms = max(0, int(float(ev.get("at_sec", 0.0)) * 1000))
                lbl = f"[sfx_{idx}]"
                filter_parts.append(f"[{idx}:a]adelay={delay_ms}|{delay_ms},volume=0.85{lbl}")
                mix_labels.append(lbl)

            n_mix = len(mix_labels)
            post_stage = f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11" if target_lufs is not None else "alimiter=limit=0.95:attack=5:release=50"
            filter_parts.append(f"{''.join(mix_labels)}amix=inputs={n_mix}:duration=first:normalize=0,{post_stage}[master]")
            fc = ";".join(filter_parts)

            subprocess.run(
                [ffmpeg, "-y", *inputs, "-filter_complex", fc, "-map", "[master]", "-ar", "44100", "-ac", "2", str(out_audio)],
                check=True,
                capture_output=True,
            )
            return {
                "master_audio": str(out_audio),
                "target_lufs": target_lufs,
                "duration_sec": eff_dur,
                "sfx_count": len(sfx_events or []),
                "bgm_source": "external" if use_external_bgm else "synthesized_bed",
            }
        finally:
            if not keep_temp and work_dir.exists():
                shutil.rmtree(work_dir, ignore_errors=True)
