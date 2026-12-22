"""Rebuild the Win64 Development game module alongside the existing cooked data."""
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from uuid import uuid4


SOURCE = Path(__file__).resolve().parents[1]
ROOT = SOURCE.parent
BINARY = Path("Binaries/Win64/SafeFactoryUE.exe")


def engine_root():
    choices = [
        Path.home() / "Epic Games/UE_5.9",
        Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Epic Games/UE_5.9",
        Path("D:/Epic Games/UE_5.9"),
    ]
    if os.environ.get("UE_ROOT"):
        choices.insert(0, Path(os.environ["UE_ROOT"]))
    for path in choices:
        version = path / "Engine/Build/Build.version"
        if not version.is_file():
            continue
        info = json.loads(version.read_text(encoding="utf-8-sig"))
        if (info["MajorVersion"], info["MinorVersion"]) == (5, 9):
            return path
    raise SystemExit("Unreal Engine 5.9 설치 폴더를 UE_ROOT 환경 변수로 지정하세요.")


def replace_binary(built, target):
    # A private TemporaryDirectory on Windows restricts execution to the
    # build account. Create the file beside the game so it inherits Win64's ACL.
    staged = target.with_name(f".{target.name}.{uuid4().hex}.tmp")
    output = staged.open("xb")
    try:
        with output, built.open("rb") as source:
            shutil.copyfileobj(source, output, 1024 * 1024)
        if staged.stat().st_size != built.stat().st_size:
            raise OSError("게임 실행 파일 복사가 완료되지 않았습니다.")
        shutil.copystat(built, staged)
        os.replace(staged, target)
    finally:
        staged.unlink(missing_ok=True)


def install(built, target, backup_dir):
    # Only replace the packaged binary after the build and both copies succeed.
    if not built.is_file() or not built.stat().st_size or not target.is_file():
        raise SystemExit("빌드 결과와 실행본의 경로를 확인하세요.")
    backup_dir.mkdir(parents=True, exist_ok=True)
    name = datetime.now().strftime("SafeFactoryUE-%Y%m%d-%H%M%S-%f.exe")
    backup = backup_dir / name
    shutil.copy2(target, backup)
    print("기존 실행 파일 백업", backup)
    replace_binary(built, target)
    print("게임 실행 파일 업데이트 완료", target)


def main():
    engine = engine_root()
    build = engine / "Engine/Build/BatchFiles/Build.bat"
    cache = Path(tempfile.gettempdir()) / "SafeFactory-HUD-Build"
    cache.mkdir(parents=True, exist_ok=True)
    # MSVC reads Unreal's nested response files in the local code page.
    # Keep the compiler paths ASCII even when the game is in a Korean folder.
    work = cache / "Project"
    work.mkdir(exist_ok=True)
    project = work / "SafeFactoryUE.uproject"
    shutil.copy2(SOURCE / project.name, project)
    shutil.copytree(SOURCE / "Source", work / "Source", dirs_exist_ok=True)
    env = os.environ.copy()
    sdk_path = cache / "AutoSDK.txt"
    if not env.get("UE_SDKS_ROOT") and sdk_path.is_file():
        sdk = Path(sdk_path.read_text(encoding="utf-8-sig").strip())
        if (sdk / "HostWin64/Win64").is_dir():
            env["UE_SDKS_ROOT"] = str(sdk)
    env["UBA_ROOT"] = str(cache / "UBA")
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    env["DOTNET_CLI_HOME"] = str(cache)
    env["USERPROFILE"] = str(cache)
    env["HOME"] = str(cache)
    for key, subdir in (("LOCALAPPDATA", "Local"), ("APPDATA", "Roaming")):
        (cache / subdir).mkdir(exist_ok=True)
        env[key] = str(cache / subdir)
    args = [str(build), "SafeFactoryUE", "Win64", "Development", f"-Project={project}",
            f"-Log={cache / 'UBT.log'}", f"-UBARootDir={env['UBA_ROOT']}", "-WaitMutex",
            "-NoHotReloadFromIDE", "-NoUBA", "-NoXGE", "-MaxParallelActions=3", "-NoSharedPCH", "-NoPCH"]
    print("Unreal Engine", engine, flush=True)
    result = subprocess.run(args, cwd=work, env=env)
    if result.returncode:
        print("빌드 실패로 기존 실행 파일을 유지했습니다. 로그", cache / "UBT.log")
        raise SystemExit(result.returncode)
    install(work / BINARY, ROOT / "Game/SafeFactoryUE" / BINARY, SOURCE / "Saved/HudBackups")


if __name__ == "__main__":
    main()
