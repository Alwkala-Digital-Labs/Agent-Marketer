from __future__ import annotations
import argparse
import base64
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

here=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description="Create a tenant-isolated Remotion video project from the boilerplate.")
parser.add_argument("--client",required=True);parser.add_argument("--campaign",required=True)
parser.add_argument("--output",type=Path,default=Path("data/reports/video-projects"))
runtime_default=Path(os.environ.get("REMOTION_RUNTIME_ROOT",str(here.parents[1]/"toolchains"/"remotion")))
parser.add_argument("--toolchain-root",type=Path,default=runtime_default,help="Shared Remotion runtime; defaults to REMOTION_RUNTIME_ROOT or <workspace>/toolchains/remotion.")
args=parser.parse_args()
def slug(value):
    value=re.sub(r"[^a-z0-9-]+","-",value.strip().lower()).strip("-")
    if not value: raise SystemExit("Client and campaign must produce non-empty lowercase slugs.")
    return value
client,campaign=slug(args.client),slug(args.campaign)
target=(args.output.resolve()/client/campaign)
if target.exists(): raise SystemExit(f"Refusing to overwrite existing project: {target}")
toolchain=args.toolchain_root.resolve() if args.toolchain_root else None
if toolchain:
    modules=toolchain/"node_modules"
    required={
        "remotion": "4.0.506",
        "@remotion/captions": "4.0.506",
        "@remotion/cli": "4.0.506",
        "@remotion/fonts": "4.0.506",
        "@remotion/google-fonts": "4.0.506",
        "@remotion/layout-utils": "4.0.506",
        "@remotion/media": "4.0.506",
        "@remotion/transitions": "4.0.506",
        "react": "19.0.0",
        "react-dom": "19.0.0",
        "typescript": "5.8.3",
    }
    absent=[name for name in required if not (modules/name/"package.json").is_file()]
    if absent: raise SystemExit(f"Shared toolchain is missing required packages: {', '.join(absent)}")
    versions={name:json.loads((modules/name/"package.json").read_text(encoding="utf-8")).get("version") for name in required}
    mismatched=[f"{name}={version} (need {required[name]})" for name,version in versions.items() if version!=required[name]]
    if mismatched: raise SystemExit("Shared toolchain version mismatch: "+", ".join(mismatched))
target.parent.mkdir(parents=True,exist_ok=True)
shutil.copytree(here,target,ignore=shutil.ignore_patterns("node_modules","out",".git","package-lock.json"))
(target/"public/assets/video").mkdir(parents=True,exist_ok=True)
(target/"public/assets/audio").mkdir(parents=True,exist_ok=True)
(target/"public/assets/brand").mkdir(parents=True,exist_ok=True)
(target/"public/assets/fonts").mkdir(parents=True,exist_ok=True)
if toolchain:
    project_package=target/"package.json"
    project_json=json.loads(project_package.read_text(encoding="utf-8"))
    project_json["shared_toolchain"]="node_modules junction to existing Remotion installation; do not run npm install here"
    project_package.write_text(json.dumps(project_json,indent=2)+"\n",encoding="utf-8")
    link=target/"node_modules"
    if os.name=="nt":
        command=f"New-Item -ItemType Junction -Path '{str(link).replace(chr(39),chr(39)*2)}' -Target '{str(toolchain/'node_modules').replace(chr(39),chr(39)*2)}' | Out-Null"
        encoded=base64.b64encode(command.encode("utf-16le")).decode("ascii")
        subprocess.run(["powershell.exe","-NoProfile","-NonInteractive","-EncodedCommand",encoded],check=True)
    else:
        os.symlink(toolchain/"node_modules",link,target_is_directory=True)
brand_path=target/"brand.json"
brand=json.loads(brand_path.read_text(encoding="utf-8"));brand["tenant_id"]=client;brand["brand_name"]=client
brand_path.write_text(json.dumps(brand,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Created {target}\nAdd this tenant's assets, then edit brand.json, assets.json, and timeline.json.")
if toolchain: print(f"Linked shared Remotion installation from {toolchain/'node_modules'}")
